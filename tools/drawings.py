"""Draws Sweep & Stove's pictures: the chimney in section, the chimney fire steps, the sweeping year and how often to sweep.
    pip install --break-system-packages cairosvg uharfbuzz fonttools pillow
    python3 tools/drawings.py
Advice and figures are copied from the guides and data/official. If a guide changes, change the words here and run it again."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site"); sys.path.insert(0, os.path.join(ROOT, "tools", "carto")); MAN = os.path.join(ROOT, "data/pictures.json")
from sketch import *
LIME, CARD, INK, INK2, RULE, RULE2, SOOT, SOOT2, BRICK, BTINT, BRASS, FLAME = "#F0F1EC", "#FFFFFF", "#1D1F21", "#4B5054", "#CDD0C9", "#E2E4DE", "#232629", "#3A4046", "#9E3520", "#F3E2DB", "#8C6D2C", "#D9661B"
ROOM, ROOM2, MORT, BR2 = "#FAF6EC", "#F4EDDD", "#C98B78", "#B24A31"
B, M, X = "arch6", "ss", "arch8"


def wrap(a, x, y, txt, size, font, fill, w, lh, anchor="start"):
    L, cur = [], ""
    for t in txt.split():
        if width((cur + " " + t).strip(), size, font) > w: L.append(cur); cur = t
        else: cur = (cur + " " + t).strip()
    L.append(cur)
    for i, l in enumerate(L): a.text(x, y + i * lh, l, size, font, fill, anchor)
    return y + (len(L) - 1) * lh


def bricks(a, x, y, w, h, bh=20, bw=46, id="b"):
    """Brickwork, stretcher bond."""
    a.rect(x, y, w, h, MORT); c = f"{id}{len(a.defs)}"; a.clip(c, f"M{x} {y}h{w}v{h}h-{w}Z"); a.open(clip_path=f"url(#{c})"); r = 0; yy = y
    while yy < y + h:
        xx = x - (bw / 2 if r % 2 else 0); k = 0
        while xx < x + w: a.rect(xx + 1.6, yy + 1.6, bw - 3.2, bh - 3.2, (BRICK, BR2, "#A83E27")[(k * 7 + r * 5) % 3], r=1.4); xx += bw; k += 1
        yy += bh; r += 1
    a.close()


def brush(a, x, y, r, hub=FLAME, col=SOOT, squash=1.0):
    """A sweep's brush head, seen side on when squashed."""
    n_ = 46
    for i in range(n_):
        t = 2 * math.pi * i / n_; q = r * (1 if i % 2 else .9); a.line([(x, y), (x + q * math.cos(t), y + q * math.sin(t) * squash)], col, max(1.6, r * .035))
    a.ellipse(x, y, r * .24, r * .24 * max(squash, .55), hub, SOOT, max(1.4, r * .03))


def flames(a, x, y, w, h):
    """x is the middle, y the bottom."""
    a.path(f"M{x - w * .5} {y}C{x - w * .62} {y - h * .5} {x - w * .22} {y - h * .52} {x - w * .26} {y - h * .92}C{x - w * .02} {y - h * .74} {x} {y - h * .6} {x + w * .04} {y - h * 1.0}C{x + w * .3} {y - h * .74} {x + w * .22} {y - h * .55} {x + w * .4} {y - h * .66}C{x + w * .62} {y - h * .3} {x + w * .52} {y - h * .1} {x + w * .5} {y}Z", FLAME)
    a.path(f"M{x - w * .3} {y}C{x - w * .36} {y - h * .34} {x - w * .1} {y - h * .36} {x - w * .08} {y - h * .62}C{x + w * .1} {y - h * .46} {x + w * .12} {y - h * .36} {x + w * .2} {y - h * .46}C{x + w * .36} {y - h * .2} {x + w * .32} {y - h * .08} {x + w * .3} {y}Z", "#F4A93A")
    a.path(f"M{x - w * .13} {y}C{x - w * .16} {y - h * .2} {x - w * .02} {y - h * .2} {x} {y - h * .36}C{x + w * .12} {y - h * .22} {x + w * .15} {y - h * .1} {x + w * .13} {y}Z", "#FBE3A6")


def stove(a, x, y, k=1.0, lit=True, pipe=0, opened=False):
    """A wood burning stove. x is the middle, y the hearth; 180 by 190 at k = 1."""
    if pipe: a.rect(x - 21 * k, y - 190 * k - pipe, 42 * k, pipe + 6 * k, SOOT2); a.rect(x - 27 * k, y - 198 * k, 54 * k, 11 * k, SOOT)
    for q in (-1, 1): a.path(f"M{x + q * 74 * k} {y - 26 * k}l{q * 8 * k} {26 * k}h{-q * 20 * k}l{-q * 4 * k} {-26 * k}Z", SOOT)
    a.rect(x - 90 * k, y - 176 * k, 180 * k, 154 * k, SOOT, r=7 * k); a.rect(x - 98 * k, y - 190 * k, 196 * k, 17 * k, SOOT2, r=4 * k); a.rect(x - 72 * k, y - 160 * k, 144 * k, 110 * k, "#15181A" if not lit else "#3A1B10", SOOT2, 6 * k, r=9 * k)
    if lit:
        c = f"st{len(a.defs)}"; a.grad(c, [(0, "#5A2411"), (1, "#C24E16")]); a.rect(x - 62 * k, y - 150 * k, 124 * k, 90 * k, f"url(#{c})", r=5 * k); flames(a, x, y - 66 * k, 92 * k, 74 * k)
        for q, s in ((-24, 8), (22, -7)): a.open(transform=f"rotate({s} {x + q * k} {y - 66 * k})"); a.rect(x + q * k - 34 * k, y - 73 * k, 68 * k, 14 * k, "#5B3A21", r=7 * k); a.circle(x + q * k + 29 * k, y - 66 * k, 6 * k, "#C99B66"); a.close()
    elif opened:
        a.poly([(x + 72 * k, y - 160 * k), (x + 118 * k, y - 172 * k), (x + 118 * k, y - 38 * k), (x + 72 * k, y - 50 * k)], SOOT2); a.poly([(x + 82 * k, y - 146 * k), (x + 108 * k, y - 152 * k), (x + 108 * k, y - 58 * k), (x + 82 * k, y - 62 * k)], "#8FA0A6", opacity=".55")
    if not opened: a.rect(x + 56 * k, y - 116 * k, 9 * k, 30 * k, BRASS, r=4 * k)
    for q in range(5): a.rect(x - 46 * k + q * 20 * k, y - 38 * k, 11 * k, 6 * k, "#0F1112" if lit else SOOT2, r=2 * k)


def alarm(a, x, y, k=1.0):
    a.circle(x, y, 20 * k, "#fff", INK, 3 * k); a.circle(x, y, 6 * k, RULE, INK, 2 * k); a.circle(x + 11 * k, y - 9 * k, 2.8 * k, FLAME)


def badge(a, x, y, num, r=27): a.circle(x, y, r + 3, "#fff"); a.circle(x, y, r, BRICK); a.text(x, y + r * .36, str(num), r * 1.05, X, "#fff", "middle")


def chimney(kind="desk"):
    """The house cut through the chimney while a sweep is at work, with the brush out of the pot."""
    WW = 1860 if kind == "desk" else 1600; a = Art(WW, 1390, LIME); a.open(transform="translate(0 60)"); g = 1230; ox = 380 if kind == "desk" else 250; cx = ox + 550                      # cx is the middle of the flue
    # sky: a few birds
    for bx, by, s in ((ox + 130, 150, 1), (ox + 190, 118, .8), (ox + 960, 190, .9))[:2 if kind == "desk" else 3]: a.path(f"M{bx} {by}q{13 * s} {-13 * s} {24 * s} 0q{11 * s} {-13 * s} {24 * s} 0", None, INK2, 3.4)
    # roof in section
    L, R = ox + 40, ox + 1060; a.poly([(L - 20, 612), (cx - 118, 306), (cx + 118, 306), (R + 20, 612)], "#E5E3D6")
    for q in (-1, 1):
        for t in (.22, .44, .66, .88): x = cx + q * (118 + (R + 20 - cx - 118) * t); a.line([(x, 306 + 306 * t + 14), (x, 600)], "#CFCBBB", 7)
    a.rect(L, 612, R - L, g - 612, ROOM)
    a.rect(L, 612, R - L, 290, ROOM2); a.rect(L, 922, R - L, g - 922, ROOM)
    # loft bits
    a.rect(cx - 330, 556, 78, 50, "#fff", INK2, 3); a.line([(cx - 330, 574), (cx - 252, 574)], INK2, 2); a.rect(cx + 214, 540, 92, 66, "#D9CDB4", INK2, 3); a.line([(cx + 214, 562), (cx + 306, 562)], INK2, 2)
    # chimney breast and stack
    bricks(a, cx - 118, 176, 236, g - 176, 22, 50); a.rect(cx - 134, 160, 268, 22, "#C9B79A", INK, 3); a.rect(cx - 126, 182, 252, 10, SOOT)
    a.rect(cx - 47, 120, 94, g - 330, "#17191B"); a.rect(cx - 47, 160, 9, g - 370, "#5E666C"); a.rect(cx + 38, 160, 9, g - 370, "#5E666C")     # flue with its liner
    for i, y in enumerate(range(330, 860, 46)): a.path(f"M{cx - 38} {y}q{10 + (i % 3) * 5} 8 0 {24 + (i % 2) * 8}Z", "#4A3A2A"); a.path(f"M{cx + 38} {y + 20}q-{9 + (i % 4) * 4} 9 0 {22 + (i % 3) * 6}Z", "#4A3A2A")
    if kind != "fire": a.path(f"M{cx + 4} {g - 128}C{cx + 14} {g - 330} {cx - 14} 700 {cx} 120", None, "#C98F4B", 7)
    a.path(f"M{cx - 58} 162l8 -78h100l8 78Z", "#B9583A", INK, 3.4); a.rect(cx - 62, 76, 124, 15, "#A34A2F", INK, 3.4, r=3); a.ellipse(cx, 78, 48, 7, "#17191B")
    if kind != "fire": a.line([(cx, 79), (cx, 30)], "#C98F4B", 7); brush(a, cx, 26, 80, squash=.36)
    else:
        flames(a, cx, 88, 116, 128)
        for dx, dy, r in ((-70, -6, 5), (62, -20, 6), (86, 30, 4), (-52, -34, 4), (30, -44, 5), (-96, 36, 4)): a.circle(cx + dx, dy, r, "#F4A93A")
    for y in (460, 700, 880): a.rect(cx - 6, y, 13, 18, BRASS, r=2)
    # roof covering, cut
    for q in (-1, 1): a.line([(cx + q * 122, 300), (cx + q * (R + 34 - cx), 622)], SOOT, 24); a.line([(cx + q * 122, 283), (cx + q * (R + 44 - cx), 612)], BRICK, 7)
    a.path(f"M{cx - 120} 318l-22 -10v-22l22 -6ZM{cx + 120} 318l22 -10v-22l-22 -6Z", "#8A9297")
    # floors and walls
    for b in ((L - 22, 602, 22, g - 602), (R, 602, 22, g - 602)): a.rect(*b, SOOT)
    for y in (602, 902): a.rect(L - 22, y, cx - 118 - L + 22, 20, SOOT); a.rect(cx + 118, y, R + 22 - cx - 118, 20, SOOT)
    a.rect(0, g, WW, 100, "#DCDDD3"); a.rect(0, g, WW, 8, SOOT); a.rect(L - 30, g, R - L + 60, 26, SOOT)
    for i in range(0, WW, 50): a.line([(i, g + 60), (i + 20, g + 42)], "#C2C4B8", 3.4)
    # bedroom
    a.rect(L + 40, 680, 112, 108, "#CFDCE0", INK, 4); a.line([(L + 96, 680), (L + 96, 788)], INK, 3); a.rect(L + 32, 788, 128, 9, "#fff", INK, 2.6)
    a.rect(L + 176, 842, 150, 34, "#fff", INK, 3.6, r=5); a.rect(L + 168, 872, 166, 14, INK); a.rect(L + 174, 886, 10, 16, INK); a.rect(L + 318, 886, 10, 16, INK); a.path(f"M{L + 196} 860v-18q0 -20 20 -20h96q14 0 14 18v20Z", SOOT2); a.rect(L + 176, 818, 40, 26, "#fff", INK, 3, r=7); a.rect(L + 164, 776, 11, 126, INK)
    a.rect(cx + 210, 700, 92, 74, "#fff", INK, 3.4); a.path(f"M{cx + 220} 764l24 -34 18 20 14 -16 16 30Z", RULE); a.rect(R - 128, 800, 92, 102, "#C9B08A", INK, 3.4); a.line([(R - 128, 850), (R - 36, 850)], INK, 2.6); a.circle(R - 82, 826, 4, INK); a.circle(R - 82, 876, 4, INK)
    # living room: opening, stove, dust sheet, sweep
    a.rect(cx - 150, 1006, 300, 20, "#7A5230", INK, 3); a.path(f"M{cx - 104} {g}V1026H{cx + 104}V{g}Z", "#17191B"); stove(a, cx, g - 8, .92, lit=False, opened=True, pipe=40)
    a.path(f"M{cx - 330} {g}q30 -16 90 -13t150 -3h170q60 -2 110 6t90 10Z", "#fff", RULE, 2.4)
    a.path(f"M{cx + 4} {g - 122}C{cx - 6} {g - 74} {cx - 60} {g - 66} {cx - 142} {g - 74}", None, "#C98F4B", 7)
    px = cx - 214                                                                        # the sweep, kneeling
    a.path(f"M{px - 58} {g - 8}q-6 -40 28 -44l66 -4q24 2 22 26l-4 22Z", SOOT2); a.path(f"M{px + 34} {g - 34}l38 4q12 4 10 22h-46Z", SOOT); a.path(f"M{px - 44} {g - 44}q-8 -92 38 -100q46 -2 48 44l-4 60Z", BRICK)
    a.path(f"M{px + 4} {g - 118}q34 6 54 40l22 6", None, "#87301C", 21); a.circle(px + 84, g - 72, 11, "#D9A47C"); a.path(f"M{px - 6} {g - 122}q-10 30 16 52l64 -4", None, "#87301C", 21); a.circle(px + 80, g - 76, 11, "#D9A47C")
    a.circle(px + 14, g - 170, 27, "#D9A47C"); a.path(f"M{px - 18} {g - 176}q2 -28 34 -28q28 0 28 22l14 6v7h-72Z", SOOT); a.path(f"M{px - 14} {g - 172}q-6 18 8 26l-2 -26Z", "#6B4326")
    # vacuum
    a.rect(cx + 196, g - 96, 82, 78, FLAME, INK, 3.6, r=9); a.rect(cx + 188, g - 110, 98, 20, SOOT, r=6); a.circle(cx + 212, g - 14, 11, INK); a.circle(cx + 262, g - 14, 11, INK); a.path(f"M{cx + 200} {g - 78}q-46 -10 -58 26t-40 30", None, SOOT2, 10)
    a.rect(R - 116, g - 66, 86, 58, "#A9845A", INK, 3.4, r=5)
    for i, (dx, dy) in enumerate(((-98, -78), (-72, -82), (-46, -77))): a.circle(R + dx, g + dy, 15, "#C99B66", INK, 3); a.circle(R + dx, g + dy, 6, None, "#8A6238", 2)
    alarm(a, R - 70, 1010, 1.05)
    if kind in ("bare", "fire"): a.close(); return a
    if kind == "phone":
        for i, (x, y) in enumerate([(cx + 88, 132), (cx, 560), (cx - 88, 800), (cx - 108, 34), (cx + 2, g - 186), (R - 70, 1010)]): badge(a, x, y, i + 1, 42)
        a.close(); return a
    def lab(x, y, big, small, anchor, to, elbow):
        a.line([(x + (-16 if anchor == "start" else 16), y - 13), elbow, to], INK, 2.2); a.circle(to[0], to[1], 7, "#fff", INK, 2.2); a.text(x, y, big, 37, B, INK, anchor)
        for i, t in enumerate(small): a.text(x, y + 42 + 37 * i, t, 31, M, INK2, anchor)
    lab(1396, 88, "Brush and rods", ("pushed up from the hearth",), "start", (cx + 72, 30), (1300, 74)); lab(1396, 214, "Chimney pot", ("a cowl or guard keeps", "out rain and birds"), "start", (cx + 58, 124), (1300, 200))
    lab(480, 214, "Flue", ("where soot and", "tar build up"), "end", (cx - 22, 420), (570, 200)); lab(1500, 420, "Flue liner", ("a lined flue still", "needs sweeping"), "start", (cx + 42, 500), (1430, 406))
    lab(346, 760, "Chimney breast", ("runs up through", "the rooms above"), "end", (cx - 96, 850), (420, 747)); lab(346, 1030, "Stove", ("wood and house coal", "leave the most soot"), "end", (cx - 70, 1066), (430, 1017))
    lab(1500, 930, "Carbon monoxide", ("alarm: fit one in any", "room with a fire", "or a stove"), "start", (R - 50, 1002), (1452, 922)); a.close(); return a


def person(a, x, y, h, top, skin="#D9A47C", hair=INK, facing=1):
    """A simple standing figure. x is the middle, y the feet, h the height."""
    k = h / 100; a.path(f"M{x - 13 * k} {y - 40 * k}h{26 * k}l{4 * facing * k} {40 * k}h{-12 * k}l{-5 * k} {-30 * k}l{-5 * k} {30 * k}h{-12 * k}Z", SOOT2); a.path(f"M{x - 15 * k} {y - 38 * k}v{-24 * k}q0 {-14 * k} {15 * k} {-14 * k}t{15 * k} {14 * k}v{24 * k}Z", top); a.path(f"M{x + 10 * facing * k} {y - 66 * k}l{13 * facing * k} {18 * k}", None, top, 8 * k); a.circle(x, y - 87 * k, 11 * k, skin); a.path(f"M{x - 12 * k} {y - 87 * k}q0 {-14 * k} {12 * k} {-14 * k}t{12 * k} {12 * k}q{-10 * k} {-6 * k} {-16 * k} {-2 * k}Z", hair)


STEPS = ["Get everyone out of the room and shut the door", "Call 999 and ask for the fire service", "If it's safe, shut the stove's air vents", "Move furniture and rugs away", "Feel the chimney breast in other rooms for heat"]


def fire(phone=False):
    """What to do in a chimney fire, in the order the guide gives."""
    def panel(i):
        b = Art(300, 280); b.rect(0, 0, 300, 280, ROOM); b.rect(0, 236, 300, 44, "#DCDDD3"); b.rect(0, 234, 300, 5, SOOT)
        if i == 0:
            b.rect(28, 48, 112, 188, SOOT); b.rect(38, 58, 92, 178, BRICK); b.rect(50, 72, 68, 62, BR2, "#7E2816", 2.4); b.rect(50, 148, 68, 74, BR2, "#7E2816", 2.4); b.circle(118, 148, 5, "#E9C46A"); b.path("M38 236q46 -12 92 0Z", "#F4A93A"); person(b, 186, 236, 138, FLAME); person(b, 236, 236, 92, "#5E7F86", "#C98B66", "#6B4326"); arrow(b, 278, 176, 0, 12, INK); b.line([(256, 176), (272, 176)], INK, 5)
        if i == 1:
            b.rect(92, 34, 116, 188, SOOT, r=16); b.rect(101, 50, 98, 146, "#fff", r=4); b.text(150, 122, "999", 46, X, BRICK, "middle"); b.circle(150, 162, 17, "#3F8F5B"); b.path("M142 157q8 14 16 9l4 4q-6 6 -13 3 -9 -4 -12 -13 0 -5 4 -7Z", "#fff"); [b.path(f"M{222 + q * 16} {92 - q * 10}q{12 + q * 4} {34 + q * 10} 0 {70 + q * 20}", None, FLAME, 6) for q in range(2)]; [b.path(f"M{78 - q * 16} {92 - q * 10}q{-12 - q * 4} {34 + q * 10} 0 {70 + q * 20}", None, FLAME, 6) for q in range(2)]
        if i == 2:
            b.rect(56, 218, 188, 18, "#B9B4A3"); stove(b, 150, 220, .92, lit=True, pipe=50); b.line([(108, 238), (192, 238)], INK, 1); b.rect(96, 246, 108, 13, SOOT, r=6); b.rect(98, 248, 40, 9, FLAME, r=4); arrow(b, 132, 270, 180, 10, INK); b.line([(140, 270), (188, 270)], INK, 5)
        if i == 3:
            bricks(b, 0, 40, 104, 196, 18, 42); b.path("M0 236V120H72V236Z", "#17191B"); flames(b, 34, 234, 54, 74); b.path("M172 236v-74q0 -22 22 -22h52q22 0 22 22v74Z", SOOT2); b.rect(158, 178, 28, 52, INK2, r=11); b.rect(254, 178, 28, 52, INK2, r=11); b.rect(182, 196, 76, 32, INK2, r=6); b.rect(168, 230, 10, 8, INK); b.rect(262, 230, 10, 8, INK); b.line([(118, 206), (142, 206)], INK, 5); arrow(b, 148, 206, 0, 12, INK); b.rect(150, 246, 140, 13, BRASS, r=6)
        if i == 4:
            bricks(b, 0, 0, 150, 236, 20, 46); [b.path(f"M{70 + q * 26} {204 - q * 8}q-9 -20 0 -36t0 -36", None, "#F4A93A", 6) for q in range(3)]; person(b, 226, 236, 170, "#5E7F86"); b.path("M210 126L150 112", None, "#4F6E75", 14); b.path("M156 104l-16 -3v22l16 -3Z", "#D9A47C")
        return b
    a = Art(1600, 466, CARD) if not phone else Art(900, 1240, CARD)
    for i, t in enumerate(STEPS):
        p = panel(i); body = f'<defs>{"".join(p.defs)}</defs>{"".join(p.o)}'.replace('id="b', f'id="f{i}b').replace("url(#b", f"url(#f{i}b").replace('id="st', f'id="f{i}st').replace("url(#st", f"url(#f{i}st")
        if not phone: x = 24 + i * 314; a.raw(f'<svg x="{x}" y="24" width="296" height="276" viewBox="0 0 300 280">{body}</svg>'); badge(a, x + 26, 346, i + 1, 24); wrap(a, x + 62, 356, t, 27, B, INK, 232, 35)
        else: y = 20 + i * 242; a.raw(f'<svg x="20" y="{y}" width="236" height="220" viewBox="0 0 300 280">{body}</svg>'); badge(a, 304, y + 56, i + 1, 31); wrap(a, 356, y + 68, t, 38, B, INK, 520, 48)
    return a


FUEL = [("Wood", 4, "Quarterly while in use"), ("House coal", 2, "Twice a year"), ("Smokeless fuel", 1, "Once a year"), ("Oil", 1, "Once a year"), ("Gas", 1, "Once a year, if the flue is made for sweeping")]


def often(phone=False):
    """One brush for each sweep in a year."""
    a = Art(1600, 700, CARD) if not phone else Art(900, 1130, CARD)
    for i, (f, k, t) in enumerate(FUEL):
        if not phone:
            y = 34 + i * 130; a.text(40, y + 74, f, 40, B, INK); [brush(a, 420 + q * 122, y + 60, 50) for q in range(k)]; a.text(880, y + 71, t, 31, M, INK2)
            if i < 4: a.line([(40, y + 126), (1560, y + 126)], RULE, 2)
        else:
            y = 26 + i * 220; a.text(30, y + 44, f, 46, B, INK); a.text(30, y + 92, t, 34, M, INK2); [brush(a, 74 + q * 106, y + 150, 44) for q in range(k)]
            if i < 4: a.line([(30, y + 208), (870, y + 208)], RULE, 2)
    return a


Q = {"Jan to Mar": 2372, "Apr to Jun": 948, "Jul to Sep": 378, "Oct to Dec": 2146}          # data/official/chimney_fires_meta.json, 2023/24 to 2025/26
QC = {"Jan to Mar": BRICK, "Oct to Dec": FLAME, "Apr to Jun": "#F0B983", "Jul to Sep": "#F6E3CB"}


def wheel(a, cx, cy, R):
    """Chimney fires by season inside, and how busy sweeps are round the edge."""
    MO = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(); p = lambda r, d: (cx + r * math.sin(math.radians(d)), cy - r * math.cos(math.radians(d)))
    def ring(r0, r1, d0, d1, col):
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p(r1, d0), p(r1, d1), p(r0, d1), p(r0, d0); big = 1 if d1 - d0 > 180 else 0
        a.path(f"M{x1:.1f} {y1:.1f}A{r1} {r1} 0 {big} 1 {x2:.1f} {y2:.1f}L{x3:.1f} {y3:.1f}A{r0} {r0} 0 {big} 0 {x4:.1f} {y4:.1f}Z", col)
    for i, (k, v) in enumerate(Q.items()):
        for q in range(3): m = i * 3 + q; ring(R * .47, R * .88, m * 30 + .8, m * 30 + 29.2, QC[k]); x, y = p(R * .675, m * 30 + 15); a.text(x, y + R * .033, MO[m], R * .094, B, "#fff" if v > 2000 else INK, "middle")
    ring(R * .915, R, 150.8, 239.2, "#5E7F86"); ring(R * .915, R, 270.8, 329.2, SOOT); ring(R * .915, R, 344, 359.2, BRASS)
    a.text(cx, cy - R * .02, "77%", R * .235, X, BRICK, "middle"); a.text(cx, cy + R * .085, "of chimney fires,", R * .068, M, INK2, "middle"); a.text(cx, cy + R * .165, "October to March", R * .068, M, INK2, "middle")


def year(phone=False):
    a = Art(1600, 860, CARD) if not phone else Art(900, 1690, CARD); wheel(a, *((430, 430, 400) if not phone else (450, 430, 410)))
    x, y, k = (910, 96, 1.0) if not phone else (36, 930, 1.12); a.text(x, y, "Chimney fires in England", 38 * k, B, INK); a.text(x, y + 40 * k, "April 2023 to March 2026, by season", 27 * k, M, INK2); y += 92 * k; mx = max(Q.values()); L = 396 if not phone else 470
    for n_, v in sorted(Q.items(), key=lambda q: -q[1]): a.text(x, y + 22 * k, n_, 28 * k, B, INK); a.rect(x + 176 * k, y, L * v / mx, 30 * k, QC[n_]); a.text(x + 176 * k + L * v / mx + 14, y + 24 * k, f"{v:,}", 28 * k, B, INK); y += 50 * k
    y += 66 * k; a.text(x, y, "Getting a sweep", 38 * k, B, INK); y += 34 * k
    for col, b_, t in (("#5E7F86", "June to August", "the easiest time to get a date"), (SOOT, "October and November", "sweeps' busiest months"), (BRASS, "Late December", "many sweeps are fully booked")): a.rect(x, y + 6 * k, 30 * k, 62 * k, col, r=4); a.text(x + 50 * k, y + 32 * k, b_, 30 * k, B, INK); a.text(x + 50 * k, y + 66 * k, t, 27 * k, M, INK2); y += 98 * k
    return a


CHECKS = ["Find their entry on the register's own website", "Check that the phone number matches", "Ask who insures them", "Ask if a certificate is included"]


def paper(b, x, y, w, h, tilt=0):
    """A sweep's certificate."""
    b.open(transform=f"rotate({tilt} {x + w / 2} {y + h / 2})"); b.rect(x, y, w, h, "#fff", RULE, 2.4); b.rect(x + w * .045, y + w * .045, w * .91, h - w * .09, None, BRASS, max(1.6, w * .008)); b.text(x + w / 2, y + h * .17, "Certificate", w * .105, X, BRASS, "middle"); b.text(x + w / 2, y + h * .245, "of chimney sweeping", w * .062, B, BRASS, "middle")
    for i, q in enumerate((.74, .62, .7, .5)): b.rect(x + w * .13, y + h * (.35 + i * .085), w * q, max(3, h * .012), RULE)
    b.path(f"M{x + w * .13} {y + h * .82}q{w * .05} {-h * .08} {w * .1} {-h * .01}t{w * .09} {-h * .02}t{w * .1} {h * .01}", None, "#22364F", max(2.4, w * .013)); b.rect(x + w * .13, y + h * .85, w * .36, max(2, h * .006), INK2); brush(b, x + w * .76, y + h * .79, w * .13); b.close()


def check(phone=False):
    """Four checks to make on a sweep, in the order the registers guide gives."""
    def panel(i):
        b = Art(300, 280); b.rect(0, 0, 300, 280, ROOM)
        if i == 0:
            b.rect(34, 50, 232, 156, SOOT, r=10); b.rect(44, 60, 212, 136, "#fff", r=3); b.path("M14 224h272l-12 -18h-248Z", SOOT2); b.rect(56, 72, 188, 22, RULE2, r=11); b.circle(70, 83, 6, None, INK2, 3); b.line([(74, 87), (79, 92)], INK2, 3)
            for q in range(3): b.rect(56, 108 + q * 28, 188, 20, BTINT if q == 1 else "#F6F6F2", r=3); b.rect(66, 115 + q * 28, (92, 112, 78)[q], 6, INK2 if q != 1 else BRICK, r=3)
            b.circle(226, 146, 13, "#2F6B4F"); b.line([(220, 146), (225, 151), (233, 141)], "#fff", 4)
        if i == 1:
            for x_, col in ((52, BRICK), (168, SOOT)): b.rect(x_, 46, 82, 158, col, r=13); b.rect(x_ + 7, 60, 68, 122, "#fff", r=4); [b.rect(x_ + 15, 78 + q * 22, 52, 8, INK2 if q == 1 else RULE, r=4) for q in range(4)]
            b.circle(151, 122, 21, "#2F6B4F", "#fff", 4); b.line([(141, 122), (149, 130), (162, 114)], "#fff", 5.4)
        if i == 2:
            b.path("M150 40C188 62 214 68 236 68C238 146 204 194 150 222C96 194 62 146 64 68C86 68 112 62 150 40Z", "#5E7F86", INK, 4); b.path("M150 64C176 79 196 84 213 86C211 138 187 174 150 196Z", "#7699A0"); b.path("M112 152V122L150 92L188 122V152Z", "#fff"); b.rect(140, 126, 20, 26, BRICK); b.rect(170, 88, 13, 26, "#fff")
        if i == 3: paper(b, 74, 28, 152, 204, -4)
        return b
    a = Art(1600, 560, CARD) if not phone else Art(900, 1010, CARD)
    for i, t in enumerate(CHECKS):
        p = panel(i); body = f'<defs>{"".join(p.defs)}</defs>{"".join(p.o)}'
        if not phone: x = 26 + i * 392; a.raw(f'<svg x="{x}" y="26" width="372" height="347" viewBox="0 0 300 280">{body}</svg>'); badge(a, x + 28, 428, i + 1, 27); wrap(a, x + 70, 439, t, 31, B, INK, 300, 40)
        else: y = 20 + i * 246; a.raw(f'<svg x="20" y="{y}" width="240" height="224" viewBox="0 0 300 280">{body}</svg>'); badge(a, 308, y + 62, i + 1, 32); wrap(a, 362, y + 75, t, 40, B, INK, 510, 51)
    return a


def card(title, sub, src, crop, bg=LIME):
    """A share picture: a few words beside a close-up of a drawing."""
    a = Art(1200, 675); b = src() if callable(src) else src; b = b[0] if isinstance(b, tuple) else b; x, y, w = crop
    a.raw(f'<svg x="540" y="0" width="660" height="675" viewBox="{x} {y} {w} {w * 675 / 660:.1f}" preserveAspectRatio="xMidYMid slice"><rect x="-900" y="-900" width="4000" height="4000" fill="{bg}"/><defs>{"".join(b.defs)}</defs>{"".join(b.o)}</svg>'); a.rect(0, 0, 540, 675, SOOT); a.rect(534, 0, 7, 675, FLAME)
    L = title.split("|"); size = min([60] + [60 * 450 / max(width(l, 60, X), 1) for l in L]); y = 140
    for l in L: a.text(46, y, l, size, X, "#fff"); y += size * 1.14
    y += 8
    for l in sub.split("|"): a.text(46, y, l, 29, M, RULE); y += 40
    a.text(46, 622, "sweepandstove.co.uk", 28, B, "#F0945A"); return a


KEY = [("Chimney pot", "A cowl or guard keeps out rain and birds", "/guides/which-chimney-sweep"), ("Flue", "Where soot and tar build up", "/guides/how-often-should-you-sweep-your-chimney"), ("Chimney breast", "Feel it for heat upstairs if there's a chimney fire", "/guides/chimney-fire-what-to-do"),
       ("Brush and rods", "How often depends on what you burn", "/when-is-my-chimney-sweep-due"), ("Stove", "Who's trained to work on it", "/guides/chimney-sweep-registers-explained"), ("Carbon monoxide alarm", "Fit one in any room with a fire or stove", "")]
SWEEPING = "A house cut in half to show its chimney being swept: the sweep kneels at the stove and pushes a brush up the flue until it comes out of the chimney pot"


def main():
    man = json.load(open(MAN, encoding="utf-8")) if os.path.exists(MAN) else {}; D, H = "assets/drawings/", "assets/share/"
    def put(u, name, f, alt, cap="", q=86, **k):
        o = man.setdefault(u, {}); o.update({"kind": "drawing", "desk": D + name + ".webp", "alt": alt, "cap": cap}, **k)
        im = f(False); save(im, os.path.join(SITE, o["desk"]), q); im = f(True)
        if im is not None: o["phone"] = D + name + "-phone.webp"; save(im, os.path.join(SITE, o["phone"]), q - 4)
    def share(u, name, *a, **k): o = man.setdefault(u, {"kind": "share"}); o["share"] = H + name + ".jpg"; save(card(*a, **k).image(1200), os.path.join(SITE, o["share"]), 86)
    crop = (176, 18, 1424, 1316)
    put("/", "chimney-sweep-at-work", lambda p: chimney("phone").image(1280 if not p else 1000, crop), SWEEPING, key=KEY)
    put("/guides/how-often-should-you-sweep-your-chimney", "how-often-to-sweep-a-chimney", lambda p: often(p).image(1600 if not p else 900), "How often to have a chimney swept, by fuel: wood quarterly while in use, house coal twice a year, smokeless fuel, oil and gas once a year")
    put("/guides/how-often-should-you-sweep-your-chimney#parts", "parts-of-a-chimney-diagram", lambda p: chimney("desk").image(1860) if not p else chimney("phone").image(1000, crop), "Diagram of the parts of a chimney: pot, flue, flue liner, chimney breast, stove and carbon monoxide alarm, with a sweep's brush and rods", "The parts of a chimney with a wood burning stove, while it's being swept.", key=KEY)
    put("/guides/chimney-fire-what-to-do", "chimney-fire-what-to-do", lambda p: fire(p).image(1600 if not p else 900), "What to do in a chimney fire in five steps: " + "; ".join(t[0].lower() + t[1:] if not t.startswith("Call") else t for t in STEPS), "The five steps, from West Sussex Fire &amp; Rescue Service.")
    put("/chimney-sweeping-calendar", "when-to-book-a-chimney-sweep", lambda p: year(p).image(1600 if not p else 900), "Wheel of the sweeping year: 77% of chimney fires in England happen from October to March, sweeps are easiest to book from June to August and busiest in October and November", 'Chimney fires: <a href="/chimney-fires-england">MHCLG incident statistics</a>, three years added together.')
    put("/guides/chimney-sweep-registers-explained", "how-to-check-a-chimney-sweep", lambda p: check(p).image(1600 if not p else 900), "Four checks to make on a chimney sweep: " + "; ".join(t[0].lower() + t[1:] for t in CHECKS))
    top, hearth, close = (520, 18, 560), (430, 650, 720), (440, 900, 460); bare = lambda: chimney("bare")
    share("/", "home", "Find a|registered|chimney sweep", "Checked one by one on|HETAS, NACS and APICS", bare, hearth)
    share("/when-is-my-chimney-sweep-due", "when-is-my-chimney-sweep-due", "When is your|chimney sweep|due?", "Tell us what you burn|and when it was last swept", bare, top)
    share("/guides/how-often-should-you-sweep-your-chimney", "how-often-should-you-sweep-your-chimney", "How often|should you|sweep your|chimney?", "By fuel, from the fire service", lambda: often(True), (10, 0, 660), bg=CARD)
    share("/guides/chimney-fire-what-to-do", "chimney-fire-what-to-do", "What to do if|your chimney|catches fire", "Five steps from West Sussex|Fire & Rescue Service", lambda: chimney("fire"), (560, 4, 480))
    share("/chimney-sweeping-calendar", "chimney-sweeping-calendar", "When to book|a chimney|sweep", "Month by month", year, (10, 10, 840), bg=CARD)
    share("/guides/chimney-sweep-registers-explained", "chimney-sweep-registers-explained", "Chimney sweep|registers,|explained", "HETAS, NACS and APICS", bare, close)
    def cert(): b = Art(660, 675, "#E4E1D3"); paper(b, 118, 52, 424, 570, -3); return b
    share("/guides/what-is-a-chimney-sweep-certificate", "what-is-a-chimney-sweep-certificate", "What is a|chimney sweep|certificate?", "What it shows, and what|it doesn't promise", cert, (0, 0, 660), bg="#E4E1D3")
    share("/guides/which-chimney-sweep", "which-chimney-sweep", "Which|chimney sweep|should you|choose?", "What to check, and what to ask", bare, (660, 810, 560))
    share("/guides/", "chimney-guides", "Chimney and|stove guides", "Sweeping, registers,|certificates and chimney fires", bare, (250, 250, 1100))
    share("/about", "how-we-check", "How we check|every sweep", "Each one read on its register,|and dated", cert, (0, 0, 660), bg="#E4E1D3")
    share("/list-your-business", "list-your-business", "Are you a|registered|sweep?", "Tell us the towns you cover", bare, (560, 4, 480))
    b = Art(64, 64); brush(b, 32, 32, 30); open(os.path.join(SITE, "assets/brush.svg"), "w").write(b.svg())
    json.dump(man, open(MAN, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True); print(len(man), "entries")


if __name__ == "__main__": main()
