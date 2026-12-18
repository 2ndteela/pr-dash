"""christmas holiday theme."""
from . import theme
from ..util import asset
from .pixel import sprite, sprite_uri


SNOWFLAKE = ["w..w..w", ".w.w.w.", "..www..", "wwwwwww", "..www..", ".w.w.w.", "w..w..w"]

SANTA = [".....rrr....", "....rrrrr.ww", "...rrrrrrrww", "..wwwwwwww..", "..ssssssss..", "..skssssks..",
         "..pssssssp..", ".wwwwsswwww.", ".wwwwwwwwww.", "rrwwwwwwwwrr", "rrrwwwwwwrrr", "rrrrwwwwrrrr",
         "kkkkkggkkkkk", "rrrrrrrrrrrr", ".kkk....kkk."]

SANTA_PAL = {"r": "#d73a3a", "w": "#f0f3f6", "s": "#f2c6a0", "k": "#161b22", "g": "#e3b341", "p": "#e8908a"}

PARTRIDGE = ["......bb..", ".....bbbk.", "....bbbbbo", ".bbbbbbbb.", "bbBbbbbbb.", ".bbbbbbb..", "..BBBBB...",
             "...o..o..."]

PARTRIDGE_PAL = {"b": "#a0784a", "B": "#6b4e2e", "o": "#e3a341", "k": "#111"}

STAR = ["....g....", "....g....", "...ggg...", "ggggggggg", ".ggggggg.", "..ggggg..", "..gg.gg..", ".gg...gg.",
        "g.......g"]

BULB_COLORS = ["#f85149", "#3fb950", "#e3b341", "#4493f8", "#db61a2"]

GIFTS = ["a partridge in a pear tree", "two turtle doves", "three french hens", "four calling birds",
         "five gold rings", "six geese a-laying", "seven swans a-swimming", "eight maids a-milking",
         "nine ladies dancing", "ten lords a-leaping", "eleven pipers piping", "twelve drummers drumming"]

ORDINAL = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
           "eleventh", "twelfth"]

def light_string(n, lit, rider, rider_pal, star=False):
    """SVG string of `n` numbered bulbs on a scalloped wire; bulbs 1..lit glow; `rider` sprite sits over bulb `lit`."""
    sp, top = 40, 30
    w, h = n * sp + (sp if star else 0), 88
    wire = f"M0,{top}" + "".join(f" C{i * sp + 12},{top + 16} {i * sp + 28},{top + 16} {i * sp + sp},{top}"
                                  for i in range(n + (1 if star else 0)))
    parts = [f'<path d="{wire}" fill="none" stroke="#2d4a2d" stroke-width="2"/>']
    for i in range(n):
        x, num = i * sp + 20, i + 1
        on = num <= lit
        col = BULB_COLORS[i % len(BULB_COLORS)]
        cls = "bulb on" + (" now" if num == lit else "") if on else "bulb"
        parts.append(f'<rect x="{x - 3}" y="{top + 11}" width="6" height="6" fill="#2d4a2d"/>'
                     f'<ellipse class="{cls}" style="--c:{col};animation-delay:{-(i * 0.37) % 2:.2f}s" cx="{x}" '
                     f'cy="{top + 26}" rx="6.5" ry="9.5" fill="{col if on else "#1a2028"}" '
                     f'stroke="{col if on else "#2a323c"}"/>'
                     f'<text x="{x}" y="{top + 52}" text-anchor="middle" class="bn{" now" if num == lit else ""}">'
                     f'{num}</text>')
    if star:
        x = n * sp + 20
        parts.append(f'<g class="{"star on" if lit > n else "star"}">'
                     + sprite(STAR, {"g": "#e3b341" if lit > n else "#2a323c"}, px=2.4).replace(
                         "<svg ", f'<svg x="{x - 11}" y="{top + 12}" ', 1) + "</g>")
    if rider:
        rw = len(rider[0]) * 2.2
        rx = (min(lit, n + (1 if star else 0)) - 1) * sp + 20 - rw / 2
        ry = top + 15 - len(rider) * 2.2 - (16 if star and lit > n else 0)  # perch above the star
        parts.append(f'<g class="rider">' + sprite(rider, rider_pal, px=2.2).replace(
            "<svg ", f'<svg x="{rx:.1f}" y="{ry:.1f}" ', 1) + "</g>")
    return (f'<svg class="lights" style="max-width:{w * 1.2:.0f}px" viewBox="0 0 {w} {h}" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(parts)}</svg>')

CHRISTMAS_CSS = asset("themes/christmas.css")

@theme("christmas")
def th_christmas(today, ctx, forced=False):
    m, d = today.month, today.day
    if m == 12 and d <= 25:
        mode, day = "countdown", d
    elif (m == 12 and d >= 26) or (m == 1 and d <= 5):
        mode, day = "twelve", (d - 24) if m == 12 else d + 7  # Dec 25 = day 1 ... Jan 5 = day 12
    elif forced:
        mode, day = "countdown", 1
    else:
        return None
    if mode == "countdown":
        left = 25 - day
        head = ('<span class="hl">MERRY CHRISTMAS</span> <span class="muted">· santa made it. go be with your people.</span>'
                if left == 0 else
                f'<span class="hl">T-MINUS {left:02d} SLEEP{"S" if left != 1 else ""}</span> '
                f'<span class="muted">until christmas</span>')
        body = light_string(24, day, SANTA, SANTA_PAL, star=True)
        if left == 0:
            body += f'<div class="verse">on the first day of christmas my true love gave to me: <span class="new">{GIFTS[0]}</span></div>'
    else:
        gifts = [f'<span class="{"new" if i == day - 1 else ""}">{("and " if i == 0 and day > 1 else "") + GIFTS[i]}</span>'
                 for i in range(day - 1, -1, -1)]
        head = f'<span class="hl">THE {ORDINAL[day - 1].upper()} DAY OF CHRISTMAS</span>'
        body = (light_string(12, day, PARTRIDGE, PARTRIDGE_PAL) +
                f'<div class="verse">my true love gave to me: '
                f'{", ".join(gifts)}</div>')
    return {"name": "christmas", "accent": "#d73a3a", "tag": " ❄", "css": CHRISTMAS_CSS,
            "banner": f"<div>{head}</div>{body}",
            "empty": "nothing waiting on you. go drink some cocoa.",
            "particles": {"urls": [sprite_uri(SNOWFLAKE, {"w": "#cfe3ff"})], "dir": "fall", "count": 22,
                          "min": 12, "max": 24}}
