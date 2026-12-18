"""Config file discovery, defaults, validation, and the shared CFG dict (filled in place by cli.main)."""
from datetime import date
from pathlib import Path
import copy
import os
import re
import sys



CACHE_DIR = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "pr-dash"

OUT = CACHE_DIR / "index.html"

TEAMS_CACHE = CACHE_DIR / "teams.json"

DATA_CACHE = CACHE_DIR / "data.json"  # last fetch, for --summary --max-age

SCRIPT_CONFIG = Path(__file__).resolve().parent.parent / "config.toml"  # repo root, beside the pr-dash launcher

USER_CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "pr-dash" / "config.toml"

CONFIG_PATH = Path(os.environ["PR_DASH_CONFIG"]) if os.environ.get("PR_DASH_CONFIG") else \
    SCRIPT_CONFIG if SCRIPT_CONFIG.exists() else USER_CONFIG

DEFAULTS = {
    "port": 8765,
    "refresh_minutes": 5,
    "hide": {"drafts": True, "approved": True, "team_only": []},
    "tickets": {"url": "", "pattern": r"\b([A-Z][A-Z0-9]+-\d+)\b"},
    "weather": {"enabled": False, "location": "", "units": "fahrenheit"},
    "cache": {"teams_ttl_hours": 24},
    "themes": {"enabled": True, "disabled": [], "hemisphere": "north", "animations": True, "birthdays": []},
}

SCHEMA = {  # key -> type, for validation
    "port": int,
    "refresh_minutes": int,
    "hide": {"drafts": bool, "approved": bool, "team_only": list},
    "tickets": {"url": str, "pattern": str},
    "weather": {"enabled": bool, "location": str, "units": str},
    "cache": {"teams_ttl_hours": int},
    "themes": {"enabled": bool, "disabled": list, "hemisphere": str, "animations": bool, "birthdays": list},
}

CFG = copy.deepcopy(DEFAULTS)  # updated in place by cli.main(); import it, don't rebind it

THEME_OPTS = {"force": None, "date": None}  # from --theme / --date

def parse_birthday(s):
    """'MM-DD' -> (None, m, d); 'YYYY-MM-DD' -> (y, m, d); else None. Feb 29 is allowed."""
    m = re.fullmatch(r"(?:(\d{4})-)?(\d{2})-(\d{2})", s.strip())
    if not m:
        return None
    y, mo, d = (int(x) if x else None for x in m.groups())
    try:
        date(y or 2000, mo, d)  # 2000 is a leap year
    except ValueError:
        return None
    return y, mo, d

def load_config(path):
    """Defaults merged with the TOML file at `path` (if any), validated. Exits on bad config."""
    from .themes import THEME_ORDER  # late: themes imports CFG from here
    cfg = copy.deepcopy(DEFAULTS)
    if path.exists():
        try:
            import tomllib
        except ImportError:
            try:
                import tomli as tomllib
            except ImportError:
                sys.exit(f"pr-dash: reading {path} needs Python 3.11+ or `pip3 install tomli`")
        try:
            with open(path, "rb") as f:
                user = tomllib.load(f)
        except tomllib.TOMLDecodeError as e:
            sys.exit(f"pr-dash: {path}: {e}")

        def bad(key, why):
            sys.exit(f"pr-dash: {path}: {key}: {why}")

        for key, val in user.items():
            spec = SCHEMA.get(key)
            if spec is None:
                print(f"pr-dash: {path}: ignoring unknown key {key!r}", file=sys.stderr)
            elif isinstance(spec, dict):
                if not isinstance(val, dict):
                    bad(key, "expected a [table]")
                for sub, v in val.items():
                    if sub not in spec:
                        print(f"pr-dash: {path}: ignoring unknown key {key}.{sub}", file=sys.stderr)
                    elif not isinstance(v, spec[sub]) or (spec[sub] is int and isinstance(v, bool)):
                        bad(f"{key}.{sub}", f"expected {spec[sub].__name__}")
                    else:
                        cfg[key][sub] = v
            elif not isinstance(val, spec) or (spec is int and isinstance(val, bool)):
                bad(key, f"expected {spec.__name__}")
            else:
                cfg[key] = val

        for i, rule in enumerate(cfg["hide"]["team_only"]):
            repos, team = (rule.get("repos"), rule.get("team")) if isinstance(rule, dict) else (None, None)
            if not (isinstance(repos, list) and repos and all(isinstance(r, str) and r.count("/") == 1 for r in repos)
                    and isinstance(team, str) and team.count("/") == 1):
                bad(f"hide.team_only[{i}]", 'needs repos = ["owner/repo", ...] and team = "org/team-slug"')
        if cfg["weather"]["units"] not in ("fahrenheit", "celsius"):
            bad("weather.units", 'expected "fahrenheit" or "celsius"')
        if not 0 < cfg["port"] < 65536:
            bad("port", "out of range")
        th = cfg["themes"]
        unknown = [n for n in th["disabled"] if n not in THEME_ORDER]
        if unknown:
            bad("themes.disabled", f"unknown theme(s) {unknown}; choose from {THEME_ORDER}")
        if th["hemisphere"] not in ("north", "south"):
            bad("themes.hemisphere", 'expected "north" or "south"')
        for i, b in enumerate(th["birthdays"]):
            if not (isinstance(b, dict) and isinstance(b.get("name"), str) and b["name"].strip()
                    and isinstance(b.get("date"), str) and parse_birthday(b["date"])):
                bad(f"themes.birthdays[{i}]", 'needs name = "..." and date = "MM-DD" or "YYYY-MM-DD"')
        if cfg["refresh_minutes"] < 0:
            bad("refresh_minutes", "must be >= 0")
        if cfg["cache"]["teams_ttl_hours"] < 0:
            bad("cache.teams_ttl_hours", "must be >= 0")
    try:
        cfg["tickets"]["re"] = re.compile(cfg["tickets"]["pattern"])
    except re.error as e:
        sys.exit(f"pr-dash: tickets.pattern: {e}")
    return cfg
