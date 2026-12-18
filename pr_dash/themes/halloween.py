"""halloween holiday theme."""
from . import theme
from .pixel import sprite, sprite_uri

PUMPKIN = ["......gg.....", ".....g.......", "..ooOoooOoo..", ".oooOoooOooo.", "oooyOoooOyooo", "ooyyyoooyyyoo",
           "oooooOyOooooo", "ooyoooooooyoo", "oooyyyyyyyooo", ".oooyoyoyooo.", "..ooooooooo.."]

PUMPKIN_PAL = {"o": "#f0883e", "O": "#b0602a", "y": "#ffd33d", "g": "#3fb950"}

GHOST = ["...www...", ".wwwwwww.", "wwwwwwwww", "wwkwwwkww", "wwkwwwkww", "wwwwwwwww", "wwwwkwwww", "wwwwwwwww",
         "wwwwwwwww", "w.ww.ww.w"]

BAT = ["b.......b", "bb..b..bb", "bbbbbbbbb", ".bbbbbbb.", "..b...b.."]


@theme("halloween")
def th_halloween(today, ctx, forced=False):
    if not ((today.month, today.day) == (10, 31) or forced):
        return None
    c = ctx["counts"]
    sub = (f'{c["total"]} PR{"s" if c["total"] != 1 else ""} haunting your queue' if c["total"]
           else "nothing haunting your queue. suspicious.")
    if c["failing"]:
        sub += f' · {c["failing"]} cursed by CI'
    return {"name": "halloween", "accent": "#f0883e", "tag": " ☾",
            "css": ".hw{display:flex;gap:18px;align-items:center}"
                   ".hw .eye{animation:jack 1.6s steps(1) infinite}"
                   "@keyframes jack{0%,100%{fill:#ffd33d}38%{fill:#f0883e}44%{fill:#ffd33d}71%{fill:#e3b341}}"
                   ".hw .ghost{margin-left:auto;margin-right:24px;opacity:.85;animation:boo 3.2s ease-in-out infinite}"
                   "@keyframes boo{50%{transform:translateY(-8px);opacity:.45}}",
            "banner": f'<div class="hw">{sprite(PUMPKIN, PUMPKIN_PAL, px=5, classes={"y": "eye"})}'
                      f'<div><div class="hl big">HAPPY HALLOWEEN</div><div class="muted">{sub}</div></div>'
                      f'{sprite(GHOST, {"w": "#f0f3f6", "k": "#161b22"}, px=4, cls="spr ghost")}</div>',
            "empty": "the queue is empty. too empty. ...boo.",
            "particles": {"urls": [sprite_uri(BAT, {"b": c}) for c in ("#a371f7", "#8957e5")], "dir": "rise",
                          "count": 14, "min": 10, "max": 18}}
