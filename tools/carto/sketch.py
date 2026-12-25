"""Small drawing kit: builds an SVG from plain shapes, turns lettering into outlines with the site's own typeface, and saves pictures.
Needs: pip install --break-system-packages cairosvg uharfbuzz fonttools pillow"""
import io, math, os
import cairosvg
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
_f = {}


def _font(name):
    if name not in _f:
        p = os.path.join(HERE, "fonts", name + ".ttf"); t = TTFont(p); face = hb.Face(hb.Blob.from_file_path(p))
        _f[name] = (hb.Font(face), t.getGlyphSet(), t.getGlyphOrder(), t["head"].unitsPerEm, {})
    return _f[name]


def shape(txt, name):
    if not txt: return []
    F, gs, order, upm, cache = _font(name); b = hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(F, b, {"kern": True, "liga": True})
    return [(order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]


def width(txt, size, name):
    return sum(a for _, a, _, _ in shape(txt, name)) * size / _font(name)[3]


n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


class Art:
    def __init__(s, w, h, bg=None):
        s.w, s.h, s.o, s.defs = w, h, [], []
        if bg: s.rect(0, 0, w, h, bg)

    def raw(s, x): s.o.append(x); return s

    def attrs(s, fill, stroke, sw, extra):
        a = f' fill="{fill or "none"}"'
        if stroke: a += f' stroke="{stroke}" stroke-width="{n(sw)}"'
        for k, v in extra.items(): a += f' {k.replace("_", "-")}="{v}"'
        return a

    def rect(s, x, y, w, h, fill=None, stroke=None, sw=2, r=0, **k):
        return s.raw(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{n(r)}"' if r else "") + s.attrs(fill, stroke, sw, k) + "/>")

    def circle(s, x, y, r, fill=None, stroke=None, sw=2, **k): return s.raw(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"' + s.attrs(fill, stroke, sw, k) + "/>")

    def ellipse(s, x, y, a, b, fill=None, stroke=None, sw=2, **k): return s.raw(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(a)}" ry="{n(b)}"' + s.attrs(fill, stroke, sw, k) + "/>")

    def path(s, d, fill=None, stroke=None, sw=2, **k): return s.raw(f'<path d="{d}"' + s.attrs(fill, stroke, sw, dict({"stroke_linejoin": "round", "stroke_linecap": "round"} if stroke else {}, **k)) + "/>")

    def line(s, pts, stroke, sw=2, close=False, fill=None, **k):
        return s.path("M" + "L".join(f"{n(float(x))} {n(float(y))}" for x, y in pts) + ("Z" if close else ""), fill, stroke, sw, **k)

    def poly(s, pts, fill, **k): return s.line(pts, None, close=True, fill=fill, **k)

    def open(s, **k): return s.raw("<g" + "".join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items()) + ">")

    def close(s): return s.raw("</g>")

    def clip(s, id, d): s.defs.append(f'<clipPath id="{id}"><path d="{d}"/></clipPath>'); return s

    def grad(s, id, stops, x1=0, y1=0, x2=0, y2=1, units="objectBoundingBox"):
        s.defs.append(f'<linearGradient id="{id}" gradientUnits="{units}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>" for o, c, a in [(q + (None,))[:3] for q in stops]) + "</linearGradient>"); return s

    def text(s, x, y, txt, size, font, fill, anchor="start", halo=None, hw=0, track=0, **k):
        """y is the baseline."""
        F, gs, order, upm, cache = _font(font); q = size / upm; run = shape(txt, font); w = sum(a for _, a, _, _ in run) * q + track * max(len(run) - 1, 0)
        if anchor == "middle": x -= w / 2
        elif anchor == "end": x -= w
        d = []; cx = x
        for g, adv, ox, oy in run:
            if g not in cache:
                p = SVGPathPen(gs); gs[g].draw(p); cache[g] = p.getCommands()
            if cache[g]: d.append(f'<path transform="translate({cx + ox * q:.2f} {y - oy * q:.2f}) scale({q:.5f} {-q:.5f})" d="{cache[g]}"/>')
            cx += adv * q + track
        b = "".join(d)
        if halo and hw: s.raw(f'<g fill="{halo}" stroke="{halo}" stroke-width="{n(hw * 2 / q)}" stroke-linejoin="round">{b}</g>')
        ex = "".join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items())
        s.raw(f'<g fill="{fill}"{ex}>{b}</g>'); return w

    def svg(s):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}"><defs>{"".join(s.defs)}</defs>{"".join(s.o)}</svg>'

    def image(s, w=None, crop=None):
        im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.svg().encode(), output_width=w or s.w))).convert("RGBA"); b = Image.new("RGB", im.size, "#ffffff"); b.paste(im, mask=im.split()[3])
        if crop: k = b.width / s.w; b = b.crop(tuple(round(v * k) for v in crop))
        return b


def save(im, path, q=84):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith(".webp"): im.save(path, "WEBP", quality=q, method=6)
    elif path.endswith(".jpg"): im.save(path, "JPEG", quality=q, optimize=True, progressive=True, subsampling=0 if q > 84 else 2)
    else: im.save(path)
    return os.path.getsize(path)


def arrow(a, x, y, ang, size, fill):
    """A solid arrow head pointing along ang (degrees)."""
    r = math.radians(ang); c, s = math.cos(r), math.sin(r); P = [(size, 0), (-size * .6, size * .72), (-size * .25, 0), (-size * .6, -size * .72)]
    a.poly([(x + px * c - py * s, y + px * s + py * c) for px, py in P], fill)
