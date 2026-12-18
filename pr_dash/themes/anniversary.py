"""anniversary theme: configured [[themes.anniversaries]], ranked just below birthdays.

Each entry may set a free-form `type` ("wedding", "work", "dating", ...), shown in the title. Two types get
their own look: wedding (also used when `type` is omitted) has rings and traditional milestone gifts; work has a
briefcase and confetti. Any other type gets a heart."""
from ..util import esc
from . import theme
from .birthday import CONFETTI, occasions_on
from .pixel import sprite, sprite_uri
from .valentines import HEART

# Two rings, gold and silver, with a stone on the gold one.
RINGS = ["...c........", "..cwc.......", "...c........", "..ggg.ssss..", ".g...gs...s.", "g.....g....s",
         "g....s.g...s", "g.....g....s", ".g...gs...s.", "..ggg.ssss.."]

RINGS_PAL = {"g": "#e3b341", "s": "#c9d1d9", "c": "#79c0ff", "w": "#f0f3f6"}

BRIEFCASE = ["....BBBB....", "....B..B....", "BBBBBBBBBBBB", "BbbbbbbbbbbB", "BbbbbccbbbbB", "BBBBBccBBBBB",
             "BbbbbbbbbbbB", "BbbbbbbbbbbB", "BBBBBBBBBBBB"]

BRIEFCASE_PAL = {"B": "#6b4e2e", "b": "#8a5a32", "c": "#e3b341"}

SPARKLE = ["..w..", "..w..", "wwwww", "..w..", "..w.."]

HEARTS = [sprite_uri(HEART, {"r": "#db61a2"}), sprite_uri(HEART, {"r": "#f778ba"}),
          sprite_uri(SPARKLE, {"w": "#e3b341"}), sprite_uri(SPARKLE, {"w": "#c9d1d9"})]

# Traditional (US) wedding anniversary gifts for the milestone years.
MILESTONES = {1: "paper", 2: "cotton", 3: "leather", 5: "wood", 10: "tin", 15: "crystal", 20: "china",
              25: "silver", 30: "pearl", 35: "coral", 40: "ruby", 45: "sapphire", 50: "gold", 60: "diamond"}

ACCENTS = {25: "#c9d1d9", 50: "#e3b341", 60: "#79c0ff"}

# Look per kind: art, gem-glint class, accent, sign-off line, empty-queue line, particles.
KINDS = {
    "wedding": {"art": sprite(RINGS, RINGS_PAL, px=5, classes={"c": "gem"}), "accent": "#e3b341",
                "tail": "ship nothing today. merge nothing. celebrate.",
                "empty": "nothing to review. go make a reservation.", "particles": HEARTS},
    "work": {"art": sprite(BRIEFCASE, BRIEFCASE_PAL, px=5, classes={"c": "gem"}), "accent": "#3fb950",
             "tail": "here's to many more merges.",
             "empty": "queue's empty. take the afternoon. you've earned it.", "particles": CONFETTI, "dir": "fall",
             "count": 40, "min": 6, "max": 12},
    "other": {"art": sprite(HEART, {"r": "#db61a2"}, px=7), "accent": "#db61a2", "tail": "go celebrate.",
              "empty": "nothing to review. go celebrate.", "particles": HEARTS},
}


def kind_of(entry):
    t = (entry.get("type") or "wedding").strip().lower()
    return t if t in KINDS else "other"


def years_text(n):
    return f"{n} year{'s' if n != 1 else ''}"


@theme("anniversary")
def th_anniversary(today, ctx, forced=False):
    found = occasions_on(today, ctx["cfg"]["themes"]["anniversaries"]) or (
        [({"name": f"{ctx['me']} & github", "type": "work"}, 10)] if forced else [])
    if not found:
        return None
    look = KINDS[kind_of(found[0][0])]
    if len(found) == 1:
        entry, years = found[0]
        label = f'{entry["type"].strip()} ' if entry.get("type") else ""
        title = esc(f"HAPPY {label}ANNIVERSARY, {entry['name'].strip()}".upper())
        wedding = kind_of(entry) == "wedding"
        sub = " · ".join(esc(x) for x in (
            years_text(years) if years else "",
            f"the {MILESTONES[years]} anniversary" if wedding and years in MILESTONES else "",
            look["tail"]) if x)
        accent = ACCENTS.get(years, look["accent"]) if wedding else look["accent"]
    else:  # names may already contain "&" ("Sam & Alex"), so list them instead of joining into one title
        title = "HAPPY ANNIVERSARIES"
        sub = " · ".join(esc(e["name"].strip() + (": " + ", ".join(
            x for x in ((e.get("type") or "").strip(), years_text(y) if y else "") if x)
            if e.get("type") or y else "")) for e, y in found)
        accent = look["accent"]
    return {"name": "anniversary", "accent": accent, "tag": " ◎",
            "css": ".anv{display:flex;gap:18px;align-items:center}"
                   ".anv .gem{animation:shine 2.4s steps(1) infinite}@keyframes shine{50%{fill:#f0f3f6}}",
            "banner": f'<div class="anv">{look["art"]}<div>'
                      f'<div class="hl big">{title}</div><div class="muted">{sub}</div></div></div>',
            "empty": look["empty"],
            "particles": {"urls": look["particles"], "dir": look.get("dir", "rise"), "count": look.get("count", 18),
                          "min": look.get("min", 12), "max": look.get("max", 22)}}
