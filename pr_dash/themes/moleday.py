"""moleday holiday theme."""
from . import theme
from .pixel import sprite
from ..util import esc


MOLE = ["....bbbbbb....", "..bbbbbbbbbb..", ".bbbbbbbbbkbb.", "bbbbbbbbbbbbpp", "bbbbbbbbbbbbb.", ".bbbbbbbbbbb..",
        "..pp....pp...."]

def sci(x):
    """6.02e23 -> '6.02 × 10²³'."""
    m, e = f"{x:.2e}".split("e")
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{m} × 10{str(int(e)).translate(sup)}"

@theme("moleday")
def th_moleday(today, ctx, forced=False):
    if not ((today.month, today.day) == (10, 23) or forced):
        return None
    total = ctx["counts"]["total"]
    amount = f"{sci(total / 6.02214076e23)} mol of PRs in your queue" if total else "0 mol of PRs in your queue"
    return {"name": "moleday", "accent": "#d29922", "tag": " ⚗",
            "css": ".mole{position:relative;height:36px;border-bottom:2px dashed #6b4e2e;margin-top:6px}"
                   ".mole .spr{position:absolute;bottom:0;animation:dig 18s linear infinite}"
                   "@keyframes dig{from{left:-60px}to{left:100%}}",
            "banner": f'<div><span class="hl big">HAPPY MOLE DAY</span> <span class="muted">· N<sub>A</sub> = '
                      f'6.02214076 × 10²³ · {esc(amount)}</span></div>'
                      f'<div class="mole">{sprite(MOLE, {"b": "#6b4e2e", "k": "#111", "p": "#e8908a"}, px=4)}</div>',
            "empty": "zero PRs. that's even fewer than a mole of them."}
