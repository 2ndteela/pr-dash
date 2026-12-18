"""PR review dashboard: open PRs requesting your review, filtered and rendered as HTML.

Usage:
  pr-dash            generate and open a snapshot
  pr-dash --serve    serve on http://localhost:<port>, fresh data on every reload
  pr-dash --json     print the filtered PR data as JSON

Config (first found): --config, $PR_DASH_CONFIG, config.toml next to this script,
$XDG_CONFIG_HOME/pr-dash/config.toml (~/.config/pr-dash/config.toml).
See config.example.toml. Everything is optional; CLI flags and env vars override the file.

Weather location (first match wins):
  --weather "Lehi, UT"     place name, looked up via Open-Meteo geocoding
  --weather 40.39,-111.85  lat,lon
  --zip 10001              US zip code (also --weather 10001)
  PR_DASH_WEATHER=...      env var, any of the above (PR_DASH_ZIP, PR_DASH_LATLON also work)
  [weather] location       config file
  otherwise the browser's location
Weather is off unless [weather] enabled = true or one of the above is given; --no-weather wins.
"""
from datetime import date
from pathlib import Path
import argparse
import json
import os
import re
import sys
import webbrowser

from .config import CFG, CONFIG_PATH, OUT, THEME_OPTS, load_config
from .github import get_data
from .render import render, summary_line
from .server import serve
from .themes import THEMES, THEME_ORDER
from .util import write_private
from .weather import resolve_latlon


def main():
    ap = argparse.ArgumentParser(prog="pr-dash", description="PR review dashboard for the GitHub CLI user.")
    ap.add_argument("--serve", action="store_true", help="serve live on localhost instead of writing a snapshot")
    ap.add_argument("--json", action="store_true", help="print filtered PR data as JSON")
    ap.add_argument("--no-open", action="store_true", help="don't open the browser")
    ap.add_argument("--port", type=int, help="port for --serve (default: config, else 8765)")
    ap.add_argument("--refresh", type=int, metavar="MIN", help="--serve auto-refresh interval in minutes, 0 = off (default: config, else 5)")
    ap.add_argument("--summary", action="store_true", help="print a one-line summary (for shell prompts / tmux)")
    ap.add_argument("--max-age", type=int, default=0, metavar="SEC",
                    help="with --summary/--json: reuse the last fetch if it's newer than SEC seconds")
    ap.add_argument("--config", type=Path, help=f"config file (default: {CONFIG_PATH})")
    ap.add_argument("--weather", metavar="WHERE", help='place name, "lat,lon", or US zip')
    ap.add_argument("--zip", help="US zip code for weather")
    ap.add_argument("--no-weather", action="store_true", help="hide the weather widget")
    ap.add_argument("--theme", metavar="NAME", help="force a holiday theme (or 'none'): " + ", ".join(THEME_ORDER))
    ap.add_argument("--date", metavar="YYYY-MM-DD", type=date.fromisoformat,
                    help="pretend today is this date (to preview themes)")
    args = ap.parse_args()

    CFG.clear()
    CFG.update(load_config(args.config or CONFIG_PATH))
    if args.theme and args.theme != "none" and args.theme not in THEMES:
        ap.error(f"--theme: choose from none, {', '.join(THEME_ORDER)}")
    THEME_OPTS.update(force=args.theme, date=args.date)
    if args.refresh is not None:
        if args.refresh < 0:
            ap.error("--refresh must be >= 0")
        CFG["refresh_minutes"] = args.refresh
    if args.summary:  # before weather: keep it fast and quiet
        print(summary_line(get_data(args.max_age)))
        return
    if args.no_weather:
        CFG["weather"]["enabled"] = False
    zip_arg = args.zip or os.environ.get("PR_DASH_ZIP")
    if zip_arg and not re.fullmatch(r"\s*\d{5}(-\d{4})?\s*", zip_arg):
        sys.exit(f"--zip expects a 5-digit US zip code, got {zip_arg!r}")
    override = (args.zip or args.weather or os.environ.get("PR_DASH_WEATHER") or os.environ.get("PR_DASH_ZIP")
                or os.environ.get("PR_DASH_LATLON"))
    if override and not args.no_weather:
        CFG["weather"]["enabled"] = True  # asking for a location means you want weather
    where = override or CFG["weather"]["location"]
    CFG["weather"]["latlon"] = resolve_latlon(where) if where and CFG["weather"]["enabled"] else ""
    if args.serve:
        return serve(args.port or CFG["port"], open_browser=not args.no_open)
    data = get_data(args.max_age if args.json else 0)
    if args.json:
        print(json.dumps(data, indent=2))
        return
    write_private(OUT, render(data))
    print(f"{len(data['shown'])} PRs → {OUT}")
    if not args.no_open:
        webbrowser.open(OUT.as_uri())
