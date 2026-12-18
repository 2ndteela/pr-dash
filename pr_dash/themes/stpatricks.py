"""stpatricks holiday theme."""
from . import theme
from .pixel import sprite, sprite_uri
from ..util import esc


SHAMROCK = ["...ggg...", "..ggggg..", "gg.ggg.gg", "ggggggggg", "gggg.gggg", ".gg.d.gg.", "....d....",
            "...d.....", "..d......"]

POT = ["..yYyYy..", ".yYyyyYy.", "kkkkkkkkk", ".kkkkkkk.", ".kkkkkkk.", "..kkkkk.."]

@theme("stpatricks")
def th_stpatricks(today, ctx, forced=False):
    if not ((today.month, today.day) == (3, 17) or forced):
        return None
    c = ctx["counts"]
    luck = ("all of yours are" if not c["failing"] else
            f"{c['failing']} of yours {'is' if c['failing'] == 1 else 'are'}n't")
    bands = ["#f85149", "#f0883e", "#e3b341", "#3fb950", "#4493f8", "#a371f7"]
    arcs = "".join(f'<path d="M{6 + i * 5},62 A{54 - i * 5},{54 - i * 5} 0 0 1 {114 - i * 5},62" fill="none" '
                   f'stroke="{col}" stroke-width="5"/>' for i, col in enumerate(bands))
    rainbow = f'<svg width="120" height="64" viewBox="0 0 120 64" xmlns="http://www.w3.org/2000/svg">{arcs}</svg>'
    return {"name": "stpatricks", "accent": "#2ea043", "tag": " ☘",
            "css": ".pat{display:flex;gap:6px;align-items:flex-end}.pat .txt{margin-left:14px;align-self:center}",
            "banner": f'<div class="pat">{rainbow}{sprite(POT, {"y": "#e3b341", "Y": "#f5d76e", "k": "#30363d"}, px=4)}'
                      f'<div class="txt"><div class="hl big">HAPPY ST. PATRICK&#39;S DAY</div>'
                      f'<div class="muted">may your builds be green · {esc(luck)}</div></div></div>',
            "empty": "nothing to review. the luck of the irish.",
            "particles": {"urls": [sprite_uri(SHAMROCK, {"g": c, "d": "#2d6a2d"}) for c in ("#2ea043", "#3fb950", "#56d364")],
                          "dir": "fall", "count": 16, "min": 14, "max": 24}}
