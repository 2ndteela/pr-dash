"""maythe4th holiday theme."""
from . import theme
from .idesofmarch import roman


@theme("maythe4th")
def th_maythe4th(today, ctx, forced=False):
    if not ((today.month, today.day) == (5, 4) or forced):
        return None
    c = ctx["counts"]
    pl = lambda n, one, many: f"{n} {one if n == 1 else many}"
    crawl = (f"<b>EPISODE {roman(c['total'])}</b><b>A NEW REVIEW</b>"
             f"<p>It is a period of code review. {pl(c['needs'], 'pull request awaits', 'pull requests await')} "
             f"your approval, {pl(c['changes'], 'has', 'have')} been sent back to {'its author' if c['changes'] == 1 else 'their authors'}, "
             f"and {pl(c['failing'], 'build has', 'builds have')} fallen to the dark side of CI.</p>"
             f"<p>Armed with nothing but a keyboard and a strong cup of coffee, our reviewer sets out to "
             f"restore order to the main branch....</p>")
    return {"name": "maythe4th", "accent": "#e3b341", "tag": " ✶",
            "css": ".sw{position:relative;height:150px;margin:-10px -14px;overflow:hidden;perspective:260px;"
                   "background:radial-gradient(1px 1px at 20px 30px,#fff,transparent),radial-gradient(1px 1px at 130px 80px,#cfe3ff,transparent),"
                   "radial-gradient(1px 1px at 260px 20px,#fff,transparent),radial-gradient(1px 1px at 400px 110px,#fff,transparent),"
                   "radial-gradient(1px 1px at 520px 60px,#cfe3ff,transparent),radial-gradient(1px 1px at 330px 140px,#fff,transparent),#05070a;"
                   "background-size:600px 150px}"
                   ".sw .t{position:absolute;top:12px;left:16px;z-index:2}"
                   ".sw .crawl{position:absolute;left:50%;width:min(640px,90%);bottom:0;transform-origin:50% 100%;"
                   "transform:translateX(-50%) rotateX(28deg);color:#e3b341;text-align:justify;font-size:15px;line-height:1.5;"
                   "animation:crawl 45s linear -14s infinite}"
                   ".sw .crawl b{display:block;text-align:center;letter-spacing:.2em}"
                   "@keyframes crawl{from{transform:translateX(-50%) rotateX(28deg) translateY(110%)}"
                   "to{transform:translateX(-50%) rotateX(28deg) translateY(-160%)}}"
                   ".noanim .sw .crawl,.sw .crawl{-webkit-mask-image:linear-gradient(to top,#000 40%,transparent)}",
            "banner": f'<div class="sw"><div class="t"><span class="hl">MAY THE 4TH BE WITH YOU</span></div>'
                      f'<div class="crawl">{crawl}</div></div>',
            "empty": "these aren't the PRs you're looking for. there aren't any."}
