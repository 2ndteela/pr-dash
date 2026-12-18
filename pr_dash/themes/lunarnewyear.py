"""lunarnewyear holiday theme."""
from datetime import date

from . import theme
from .pixel import sprite


# Lunar New Year dates and zodiac animals (table; no theme outside it).
LUNAR_NEW_YEAR = {2025: "01-29", 2026: "02-17", 2027: "02-06", 2028: "01-26", 2029: "02-13", 2030: "02-03",
                  2031: "01-23", 2032: "02-11", 2033: "01-31", 2034: "02-19", 2035: "02-08", 2036: "01-28",
                  2037: "02-15", 2038: "02-04", 2039: "01-24", 2040: "02-12"}

ZODIAC = [("Rat", "鼠"), ("Ox", "牛"), ("Tiger", "虎"), ("Rabbit", "兔"), ("Dragon", "龙"), ("Snake", "蛇"),
          ("Horse", "马"), ("Goat", "羊"), ("Monkey", "猴"), ("Rooster", "鸡"), ("Dog", "狗"), ("Pig", "猪")]

LANTERN = ["....k....", "...ggg...", ".rrrrrrr.", "rrRrrrRrr", "rrRrrrRrr", "rrRrgrRrr", "rrRrrrRrr",
           "rrRrrrRrr", ".rrrrrrr.", "...ggg...", "...g.g...", "...g.g...", "....g...."]

LANTERN_PAL = {"k": "#4a525c", "g": "#e3b341", "r": "#d73a3a", "R": "#a32b2b"}

@theme("lunarnewyear")
def th_lunarnewyear(today, ctx, forced=False):
    for y in (today.year, today.year - 1):  # late-January dates can belong to last year's festival window
        if y in LUNAR_NEW_YEAR:
            start = date.fromisoformat(f"{y}-{LUNAR_NEW_YEAR[y]}")
            if -1 <= (today - start).days <= 6:
                break
    else:
        if not forced:
            return None
        y = today.year
    animal, glyph = ZODIAC[(y - 2020) % 12]
    lantern = sprite(LANTERN, LANTERN_PAL, px=4)
    return {"name": "lunarnewyear", "accent": "#d73a3a", "tag": " 福",
            "css": ".lny{display:flex;gap:18px;align-items:center}.lny .spr{transform-origin:top center;"
                   "animation:sway 3s ease-in-out infinite}.lny .spr+.spr{animation-delay:-1.5s}"
                   "@keyframes sway{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}"
                   ".lny .g{color:#e3b341;font-size:34px;line-height:1;text-shadow:0 0 10px rgba(227,179,65,.5)}",
            "banner": f'<div class="lny">{lantern}{lantern}<span class="g">{glyph}</span><div>'
                      f'<div class="hl big">HAPPY LUNAR NEW YEAR · 新年快乐</div>'
                      f'<div class="muted">year of the {animal.lower()} · may your merges be smooth and your '
                      f'diffs be small</div></div></div>',
            "empty": "nothing to review. go visit family."}
