"""anniversary theme: configured [[themes.anniversaries]], ranked just below birthdays."""
from ..util import esc
from . import theme
from .birthday import occasions_on
from .pixel import sprite, sprite_uri
from .valentines import HEART

# Two rings, gold and silver, with a stone on the gold one.
RINGS = ["...c........", "..cwc.......", "...c........", "..ggg.ssss..", ".g...gs...s.", "g.....g....s",
         "g....s.g...s", "g.....g....s", ".g...gs...s.", "..ggg.ssss.."]

RINGS_PAL = {"g": "#e3b341", "s": "#c9d1d9", "c": "#79c0ff", "w": "#f0f3f6"}

SPARKLE = ["..w..", "..w..", "wwwww", "..w..", "..w.."]

# Traditional (US) anniversary gifts for the milestone years.
MILESTONES = {1: "paper", 2: "cotton", 3: "leather", 5: "wood", 10: "tin", 15: "crystal", 20: "china",
              25: "silver", 30: "pearl", 35: "coral", 40: "ruby", 45: "sapphire", 50: "gold", 60: "diamond"}

ACCENTS = {25: "#c9d1d9", 50: "#e3b341", 60: "#79c0ff"}


def years_text(n):
    return f"{n} year{'s' if n != 1 else ''}"


@theme("anniversary")
def th_anniversary(today, ctx, forced=False):
    found = occasions_on(today, ctx["cfg"]["themes"]["anniversaries"]) or ([(f"{ctx['me']} & github", 10)]
                                                                           if forced else [])
    if not found:
        return None
    if len(found) == 1:
        name, years = found[0]
        title = f"HAPPY ANNIVERSARY, {esc(name.upper())}"
        sub = " · ".join(x for x in (
            years_text(years) if years else "",
            f"the {MILESTONES[years]} anniversary" if years in MILESTONES else "",
            "ship nothing today. merge nothing. celebrate.") if x)
        accent = ACCENTS.get(years, "#e3b341")
    else:  # names may already contain "&" ("Sam & Alex"), so list them instead of joining into one title
        title = "HAPPY ANNIVERSARIES"
        sub = " · ".join(f"{esc(n)}{f' ({years_text(y)})' if y else ''}" for n, y in found)
        accent = "#e3b341"
    return {"name": "anniversary", "accent": accent, "tag": " ◎",
            "css": ".anv{display:flex;gap:18px;align-items:center}"
                   ".anv .gem{animation:shine 2.4s steps(1) infinite}@keyframes shine{50%{fill:#f0f3f6}}",
            "banner": f'<div class="anv">{sprite(RINGS, RINGS_PAL, px=5, classes={"c": "gem"})}<div>'
                      f'<div class="hl big">{title}</div><div class="muted">{sub}</div></div></div>',
            "empty": "nothing to review. go make a reservation.",
            "particles": {"urls": [sprite_uri(HEART, {"r": "#db61a2"}), sprite_uri(HEART, {"r": "#f778ba"}),
                                   sprite_uri(SPARKLE, {"w": "#e3b341"}), sprite_uri(SPARKLE, {"w": "#c9d1d9"})],
                          "dir": "rise", "count": 18, "min": 12, "max": 22}}
