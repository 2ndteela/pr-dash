"""birthday holiday theme."""
import calendar

from ..config import parse_date
from ..util import esc
from . import theme
from .pixel import sprite, sprite_uri

CONFETTI = [sprite_uri(["cc", "cc"], {"c": c}) for c in ("#f85149", "#3fb950", "#e3b341", "#4493f8", "#db61a2", "#a371f7")]

CAKE = ["...f...f...f...", "...c...c...c...", "...c...c...c...", ".wwwwwwwwwwwww.", ".wwrwwwbwwwgww.",
        ".pwppwpppwpppw.", ".ppppppppppppp.", ".yyyyyyyyyyyyy.", ".ppppppppppppp.", ".ppppppppppppp.",
        "ddddddddddddddd"]

CAKE_PAL = {"f": "#ffb347", "c": "#cfe3ff", "w": "#f0f3f6", "r": "#f85149", "b": "#4493f8", "g": "#3fb950",
            "p": "#db61a2", "y": "#e3b341", "d": "#4a525c"}

def occasions_on(today, entries):
    """[(entry, years or None)] for config entries ({name, date, ...}) falling on `today`. Feb 29 dates land on
    Feb 28 in common years. Shared by birthdays and anniversaries."""
    out = []
    leap = calendar.isleap(today.year)
    for b in entries:
        y, m, d = parse_date(b["date"])
        if (m, d) == (2, 29) and not leap:
            d = 28
        if (m, d) == (today.month, today.day):
            out.append((b, today.year - y if y and y < today.year else None))
    return out

@theme("birthday")
def th_birthday(today, ctx, forced=False):
    people = [(e["name"].strip(), age) for e, age in occasions_on(today, ctx["cfg"]["themes"]["birthdays"])] or ([(ctx["me"], None)] if forced else [])
    if not people:
        return None
    names = " & ".join(esc(n) for n, _ in people) if len(people) < 3 else \
        ", ".join(esc(n) for n, _ in people[:-1]) + " & " + esc(people[-1][0])
    ages = " · ".join(f"{esc(n)} turns {a}" for n, a in people if a)
    return {"name": "birthday", "accent": "#db61a2", "tag": " ✦",
            "css": ".bday{display:flex;gap:18px;align-items:center}.bday .flame{animation:flick .35s steps(2) infinite}"
                   "@keyframes flick{50%{fill:#f85149}}.bday .big{font-size:20px}",
            "banner": f'<div class="bday">{sprite(CAKE, CAKE_PAL, px=4, classes={"f": "flame"})}<div>'
                      f'<div class="hl big">HAPPY BIRTHDAY, {names.upper()}</div>'
                      f'<div class="muted">{ages + " · " if ages else ""}no merge conflicts today. only cake.</div></div></div>',
            "empty": "queue's empty. it's your birthday. close the laptop.",
            "particles": {"urls": CONFETTI, "dir": "fall", "count": 40, "min": 6, "max": 12}}
