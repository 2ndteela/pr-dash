"""guyfawkes holiday theme."""
from . import theme
from .newyear import NEWYEAR_JS
from .pixel import sprite


BONFIRE = ["....f......", "...fyf..f..", "..fyyf.fyf.", "..fyyyffyf.", ".ffyyyyyyff", ".fyyywyyyf.", "..fyywwyyf.",
           "...fyyyyf..", "..bBbBbBb..", ".BbBbBbBbB.", "bBbBbBbBbBb"]

@theme("guyfawkes")
def th_guyfawkes(today, ctx, forced=False):
    if not ((today.month, today.day) == (11, 5) or forced):
        return None
    return {"name": "guyfawkes", "accent": "#f0883e", "tag": " ✺",
            "css": ".gf{position:relative;display:flex;gap:18px;align-items:center;min-height:64px}"
                   ".gf .fl{animation:flick .3s steps(2) infinite}@keyframes flick{50%{fill:#f85149}}"
                   ".gf canvas{position:absolute;inset:-10px -14px;width:calc(100% + 28px);height:calc(100% + 20px);pointer-events:none}",
            "banner": f'<div class="gf"><canvas id="fw" data-rate="0.03"></canvas>'
                      f'{sprite(BONFIRE, {"f": "#f0883e", "y": "#e3b341", "w": "#fff3c4", "b": "#6b4e2e", "B": "#4a3520"}, px=5, classes={"f": "fl"})}'
                      f'<div><div class="hl big">REMEMBER, REMEMBER THE FIFTH OF NOVEMBER</div>'
                      f'<div class="muted">gunpowder, treason and merge conflicts</div></div></div>',
            "js": NEWYEAR_JS}
