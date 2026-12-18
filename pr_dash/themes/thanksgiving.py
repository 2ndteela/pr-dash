"""thanksgiving holiday theme."""
from datetime import date, timedelta

from . import theme
from .pixel import sprite, sprite_uri


def nth_weekday(year, month, weekday, n):
    """n-th (1-based) weekday (Mon=0) of a month."""
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))

LEAF = ["...o...", ".o.o.o.", ".ooooo.", "ooooooo", ".ooooo.", "...b...", "...b..."]

LEAVES = [sprite_uri(LEAF, {"o": c, "b": "#6b4e2e"}) for c in ("#f0883e", "#d73a3a", "#e3b341", "#b0602a")]

TURKEY = ["....r.o.r....", "..r.oyyyo.r..", ".roooyyyooor.", "royyybbbyyyor", "royybbbbbyyor",
          "royybkbkbyyor", ".royybyybyyr.", "..ryybRbbyr..", "...bbbbbbb...", "...bbbbbbb...", "....bbbbb....",
          "....o...o...."]

TURKEY_PAL = {"r": "#d73a3a", "o": "#f0883e", "y": "#e3b341", "b": "#8a5a32", "k": "#111", "R": "#f85149"}

@theme("thanksgiving")
def th_thanksgiving(today, ctx, forced=False):
    day = nth_weekday(today.year, 11, 3, 4)  # US: 4th Thursday of November
    left = (day - today).days
    if not (-1 <= left <= 3 or forced):
        return None
    head = ("HAPPY THANKSGIVING" if left == 0 else
            f"{left} DAY{'S' if left != 1 else ''} TO THANKSGIVING" if left > 0 else "LEFTOVERS DAY")
    sub = {0: "close the laptop. eat something.", -1: "the pie is still good. the PRs are still here."}.get(
        left, "")
    return {"name": "thanksgiving", "accent": "#f0883e", "tag": " ❦",
            "css": ".tg{display:flex;gap:18px;align-items:center}",
            "banner": f'<div class="tg">{sprite(TURKEY, TURKEY_PAL, px=4)}<div><div class="hl big">{head}</div>'
                      f'{f"<div class=muted>{sub}</div>" if sub else ""}</div></div>',
            "empty": "nothing to review. go help in the kitchen.",
            "particles": {"urls": LEAVES, "dir": "fall", "count": 18, "min": 12, "max": 22}}
