"""Holiday theme registry: @theme decorator, priority order, and picking today's theme.

A theme function takes (today, ctx, forced=False) and returns a dict (name, accent, tag, banner, css,
js, particles, empty, numfmt) or None when it isn't active."""
from ..util import asset

THEMES = {}  # name -> fn(today, ctx, forced=False) -> theme dict, or None when not active

def theme(name):
    def reg(fn):
        THEMES[name] = fn
        return fn
    return reg

# Priority when several are active: single days beat multi-day windows.
THEME_ORDER = ["birthday", "anniversary", "newyear", "valentines", "piday", "idesofmarch", "stpatricks", "maythe4th",
               "moleday",
               "halloween", "guyfawkes", "christmas",
               "thanksgiving", "lunarnewyear", "solstice", "equinox"]

def pick_theme(today, ctx):
    """Active theme dict for `today`, honoring [themes] config and --theme. None if no theme applies.

    ctx: {"cfg": config dict, "force": theme name / "none" / None, "counts": review counts, "me": login}."""
    t = ctx["cfg"]["themes"]
    forced = ctx.get("force")
    if forced == "none" or (not forced and not t["enabled"]):
        return None
    if forced:
        return THEMES[forced](today, ctx, forced=True)
    for name in (n for n in THEME_ORDER if n in THEMES):
        if name in t["disabled"]:
            continue
        th = THEMES[name](today, ctx)
        if th:
            return th
    return None

PARTICLE_JS = asset("themes/particles.js")

THEME_CSS = asset("themes/base.css")


# Importing each theme module registers it via @theme. Keep below the definitions above (circular import).
from . import (  # noqa: E402,F401
    anniversary,
    birthday,
    christmas,
    guyfawkes,
    halloween,
    idesofmarch,
    lunarnewyear,
    maythe4th,
    moleday,
    newyear,
    piday,
    seasons,
    stpatricks,
    thanksgiving,
    valentines,
)
