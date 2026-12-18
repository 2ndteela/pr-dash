"""Pixel-art sprites: strings of palette keys rendered as crisp SVG."""
import urllib.parse
import urllib.request


def sprite(rows, pal, px=3, cls="spr", classes=None):
    """Pixel-art SVG from strings of palette keys; '.' is transparent. Horizontal runs merge into one rect."""
    w = max(map(len, rows))
    rects = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c = row[x]
            e = x + 1
            while e < len(row) and row[e] == c:
                e += 1
            if c != ".":
                k = f' class="{classes[c]}"' if classes and c in classes else ""
                rects.append(f'<rect{k} x="{x}" y="{y}" width="{e - x}" height="1" fill="{pal[c]}"/>')
            x = e
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {len(rows)}" '
            f'width="{w * px}" height="{len(rows) * px}" shape-rendering="crispEdges">{"".join(rects)}</svg>')

def sprite_uri(rows, pal):
    return "data:image/svg+xml," + urllib.parse.quote(sprite(rows, pal))
