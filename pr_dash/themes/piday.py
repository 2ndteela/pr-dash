"""piday holiday theme."""
from . import theme
from ..util import asset


PI_JS = asset("themes/piday.js")

@theme("piday")
def th_piday(today, ctx, forced=False):
    if not ((today.month, today.day) == (3, 14) or forced):
        return None
    return {"name": "piday", "accent": "#a371f7", "tag": " π",
            "css": ".pi{font-size:15px;color:var(--fg);white-space:nowrap;overflow:hidden;direction:rtl;text-align:left;"
                   "margin-top:6px;text-shadow:0 0 6px rgba(163,113,247,.5)}",
            "banner": '<div><span class="hl big">π DAY</span> <span class="muted">· <span id="pin">0</span> digits and counting</span></div>'
                      '<div class="pi"><bdi id="pi">3.</bdi></div>',
            "js": PI_JS, "empty": "queue's empty. have some pie."}
