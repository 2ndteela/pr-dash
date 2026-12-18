"""valentines holiday theme."""
from . import theme
from .pixel import sprite, sprite_uri


HEART = [".rr.rr.", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]

@theme("valentines")
def th_valentines(today, ctx, forced=False):
    if not ((today.month, today.day) == (2, 14) or forced):
        return None
    n = ctx["counts"]["needs"]
    tail = (f"{n} PR{'s' if n != 1 else ''} need{'s' if n == 1 else ''} review<br>and they're waiting on you"
            if n else "your queue is empty<br>so go find your boo")
    return {"name": "valentines", "accent": "#db61a2", "tag": " ♥",
            "css": ".vday{display:flex;gap:18px;align-items:center}.vday .spr{animation:beat 1s ease-in-out infinite}"
                   "@keyframes beat{15%{transform:scale(1.15)}30%{transform:scale(1)}}.vday .poem{line-height:1.6}",
            "banner": f'<div class="vday">{sprite(HEART, {"r": "#db61a2"}, px=7)}<div class="poem"><div class="hl">HAPPY VALENTINE&#39;S DAY</div>'
                      f'roses are <span class="bad">#f85149</span><br>violets are <span style="color:var(--link)">'
                      f'#4493f8</span><br>{tail}</div></div>',
            "empty": "no PRs. no problems. just love.",
            "particles": {"urls": [sprite_uri(HEART, {"r": c}) for c in ("#db61a2", "#f85149", "#f778ba")],
                          "dir": "rise", "count": 18, "min": 12, "max": 22}}
