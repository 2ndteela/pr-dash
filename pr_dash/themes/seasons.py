"""seasons holiday themes."""
import math
from datetime import datetime, timezone

from . import theme
from .christmas import SNOWFLAKE
from .pixel import sprite, sprite_uri
from .thanksgiving import LEAVES


def season_event(year, which):
    """Local date+time of an equinox/solstice: which = 'mar'|'jun'|'sep'|'dec'. Meeus mean formulas (±~30 min)."""
    y = (year - 2000) / 1000
    c = {"mar": (2451623.80984, 365242.37404, 0.05169, -0.00411, -0.00057),
         "jun": (2451716.56767, 365241.62603, 0.00325, 0.00888, -0.00030),
         "sep": (2451810.21715, 365242.01767, -0.11575, 0.00337, 0.00078),
         "dec": (2451900.05952, 365242.74049, -0.06223, -0.00823, 0.00032)}[which]
    jde = sum(k * y ** i for i, k in enumerate(c))
    return datetime.fromtimestamp((jde - 2440587.5) * 86400, timezone.utc).astimezone()

SUN = [".....y.....", ".y...y...y.", "..y.....y..", "....yyy....", "...yYYYy...", "yy.yYYYy.yy", "...yYYYy...",
       "....yyy....", "..y.....y..", ".y...y...y.", ".....y....."]

MOON = ["..mmmm.", ".mmm...", "mmm....", "mmm....", "mmm....", ".mmm...", "..mmmm."]

BLOSSOM = ["..p..", ".ppp.", "ppypp", ".ppp.", "..p.."]

def daylight(which, latlon):
    """'14h 52m' of daylight at `latlon` ("lat,lon") on an equinox/solstice, or '' if it's empty."""
    try:
        lat = math.radians(float(latlon.split(",")[0]))
    except (ValueError, IndexError):
        return ""
    decl = math.radians({"mar": 0, "sep": 0, "jun": 23.44, "dec": -23.44}[which])
    x = max(-1.0, min(1.0, -math.tan(lat) * math.tan(decl)))
    mins = round(2 * math.degrees(math.acos(x)) / 15 * 60)
    return f"{mins // 60}h {mins % 60:02d}m of daylight here"

def season_hit(today, months, forced):
    """(which, event datetime) if today is within a day of one of the `months` events (or forced), else None."""
    for which in months:
        ev = season_event(today.year, which)
        if abs((ev.date() - today).days) <= 1:
            return which, ev
    if forced:
        which = min(months, key=lambda w: abs((season_event(today.year, w).date() - today).days))
        return which, season_event(today.year, which)
    return None

@theme("solstice")
def th_solstice(today, ctx, forced=False):
    hit = season_hit(today, ("jun", "dec"), forced)
    if not hit:
        return None
    which, ev = hit
    summer = (which == "jun") == (ctx["cfg"]["themes"]["hemisphere"] == "north")
    light = daylight(which, ctx["cfg"]["weather"].get("latlon", ""))
    when = ev.strftime("%b %d %H:%M").lower()
    if summer:
        art, title, sub, accent = sprite(SUN, {"y": "#e3b341", "Y": "#f5d76e"}, px=5), "SUMMER SOLSTICE", \
            "", "#e3b341"
    else:
        art, title, sub, accent = sprite(MOON, {"m": "#cfe3ff"}, px=6), "WINTER SOLSTICE", \
            "it only gets brighter from here", "#4493f8"
    return {"name": "solstice", "accent": accent, "tag": " ☀" if summer else " ☾",
            "css": ".sol{display:flex;gap:18px;align-items:center}.sol .spr{animation:glow 4s ease-in-out infinite}"
                   f"@keyframes glow{{50%{{filter:drop-shadow(0 0 8px {accent})}}}}",
            "banner": f'<div class="sol">{art}<div><div class="hl big">{title}</div><div class="muted">'
                      f'{" · ".join(x for x in (sub, when, light) if x)}</div></div></div>',
            "particles": None if summer else {"urls": [sprite_uri(SNOWFLAKE, {"w": "#cfe3ff"})], "dir": "fall",
                                              "count": 14, "min": 14, "max": 26}}

@theme("equinox")
def th_equinox(today, ctx, forced=False):
    hit = season_hit(today, ("mar", "sep"), forced)
    if not hit:
        return None
    which, ev = hit
    spring = (which == "mar") == (ctx["cfg"]["themes"]["hemisphere"] == "north")
    accent = "#f778ba" if spring else "#f0883e"
    light = daylight(which, ctx["cfg"]["weather"].get("latlon", ""))
    bar = (f'<div class="eqx"><span class="d">{sprite(SUN, {"y": "#e3b341", "Y": "#f5d76e"}, px=2)}</span>'
           f'<span class="n">{sprite(MOON, {"m": "#cfe3ff"}, px=3)}</span></div>')
    return {"name": "equinox", "accent": accent, "tag": " ◐",
            "css": ".eqx{display:flex;height:30px;width:min(560px,100%);margin-top:8px;border:1px solid var(--line)}"
                   ".eqx span{flex:1;display:flex;align-items:center;justify-content:center}"
                   ".eqx .d{background:linear-gradient(90deg,#1a2a3a,#3a5a7a)}.eqx .n{background:linear-gradient(90deg,#0d1420,#05070a)}",
            "banner": f'<div><span class="hl big">{"SPRING" if spring else "AUTUMN"} EQUINOX</span> '
                      f'<span class="muted">· {ev.strftime("%b %d %H:%M").lower()}'
                      f'{" · " + light if light else ""}</span></div>{bar}',
            "particles": {"urls": [sprite_uri(BLOSSOM, {"p": c, "y": "#e3b341"}) for c in ("#f778ba", "#ffb3d9", "#f0f3f6")]
                          if spring else LEAVES, "dir": "fall", "count": 16, "min": 12, "max": 22}}
