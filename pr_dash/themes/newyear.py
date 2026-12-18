"""newyear holiday theme."""
from . import theme
from .birthday import CONFETTI
from ..util import asset, esc


NEWYEAR_JS = asset("themes/newyear.js")

@theme("newyear")
def th_newyear(today, ctx, forced=False):
    eve = today.month == 12 and today.day == 31
    if not (eve or (today.month == 1 and today.day == 1) or forced):
        return None
    nxt = today.year + 1 if today.month == 12 else today.year
    head = (f'<div class="hl big" id="nycd" data-year="{nxt}">T-MINUS --:--:-- TO {nxt}</div>' if eve or
            today.month != 1 else f'<div class="hl big">HAPPY NEW YEAR {nxt}</div>')
    sub = (f'{nxt - 1} → {nxt} · {ctx["counts"]["total"]} PRs left to carry over. no pressure.' if eve or today.month != 1
           else f'{nxt} · fresh year, same queue ({ctx["counts"]["total"]})')
    return {"name": "newyear", "accent": "#e3b341", "tag": " ✺",
            "css": ".ny{position:relative;min-height:84px;padding-top:6px}.ny .big{font-size:22px;letter-spacing:.12em}"
                   ".ny canvas{position:absolute;inset:-10px -14px;width:calc(100% + 28px);height:calc(100% + 20px);pointer-events:none}",
            "banner": f'<div class="ny"><canvas id="fw" data-rate="{0.015 if eve else 0.05}"></canvas>{head}'
                      f'<div class="muted">{esc(sub)}</div></div>',
            "js": NEWYEAR_JS,
            "particles": {"urls": CONFETTI, "dir": "fall", "count": 18, "min": 10, "max": 18}}
