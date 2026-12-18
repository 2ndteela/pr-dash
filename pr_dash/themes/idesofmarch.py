"""idesofmarch holiday theme."""
from . import theme
from .pixel import sprite


def roman(n):
    """Roman numerals; 0 is 'N' (nulla), as medieval scribes wrote it."""
    if n <= 0:
        return "N"
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
                 (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out, n = out + s, n - v
    return out

DAGGER = ["......s", ".....ss", "....ss.", "...ss..", "g.ss...", ".gs....", ".bg....", "b..g..."]

@theme("idesofmarch")
def th_idesofmarch(today, ctx, forced=False):
    if not ((today.month, today.day) == (3, 15) or forced):
        return None
    n = ctx["counts"]["changes"]
    return {"name": "idesofmarch", "accent": "#b392f0", "tag": " Ⅻ", "numfmt": roman,
            "css": ".ides{display:flex;gap:18px;align-items:center}.ides .big{letter-spacing:.3em}",
            "banner": f'<div class="ides">{sprite(DAGGER, {"s": "#c9d1d9", "g": "#e3b341", "b": "#6b4e2e"}, px=5)}<div>'
                      f'<div class="hl big">BEWARE THE IDES OF MARCH</div>'
                      f'<div class="muted">{roman(today.year)} · '
                      + (f'{roman(n)} of your reviewers requested changes. et tu?' if n else 'no knives in the queue today.')
                      + '</div></div></div>',
            "empty": "the senate has adjourned. nothing to review."}
