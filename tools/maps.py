"""Draws Sweep & Stove's maps: chimney fires by fire service, and the towns each county's sweeps say they cover.
    pip install --break-system-packages pillow numpy opencv-python-headless cairocffi pyproj
    python3 tools/maps.py
Fires come from data/official/chimney_fires.csv, towns from data/sweeps.json. A circle sits on a town, never on a sweep's address."""
import collections, csv, json, math, os, re, sys
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SITE = os.path.join(ROOT, "site"); sys.path.insert(0, os.path.join(ROOT, "tools", "carto"))
from carto import *
ST = {"sea": "#D5DCDC", "shore": [(13, "#DDE3E2"), (8, "#E5E9E7"), (3.6, "#EEF0EC")], "ramp": [(0, "#F7F6F0"), (35, "#F0EEE4"), (90, "#E1DDCD"), (170, "#CFC9B5"), (300, "#BBB29B"), (600, "#A69B84"), (1000, "#ADA38E")],
      "relief": .85, "shadow": "#3f3a30", "glow": 38, "coast": "#90999A", "river": "#A9BCC0", "edge": "#232629", "wash": "#F4F4EF", "paper": "#FFFFFF", "halo": "#FAF9F4", "town": "#4B5054", "town2": "#7F8487", "ink": "#1D1F21", "sub": "#4B5054", "title": "#1D1F21",
      "pin": "#9E3520", "pinline": "#FFFFFF", "rail": "#4B5054", "f_town": ("arch6", "arch6"), "f_pin": "arch6", "f_num": "arch8", "f_title": "arch8", "f_sub": "ss"}
CRED = "sweepandstove.co.uk. Contains OS data © Crown copyright 2026"
FRED = "sweepandstove.co.uk. Figures: MHCLG. Boundaries: ONS and OS © Crown copyright 2026"
BINS = [(0, 15, "#F6EBDD"), (15, 25, "#F3D3AE"), (25, 40, "#EDAE74"), (40, 60, "#D9661B"), (60, 100, "#9E3520"), (100, 999, "#4A170D")]
shade = lambda v: next(c for a, b, c in BINS if a <= v < b)
FRA = {"Berkshire": "Royal Berkshire", "Buckinghamshire": "Buckinghamshire & Milton Keynes", "Devon and Somerset": "Devon & Somerset", "Dorset and Wiltshire": "Dorset & Wiltshire", "Durham": "County Durham and Darlington", "Greater London": "London Fire and Emergency Planning Authority", "Hereford and Worcester": "Hereford & Worcester", "Nottinghamshire": "Nottinghamshire and City of Nottingham", "Staffordshire": "Stoke-on-Trent and Staffordshire"}
AREA = {"Sussex": ["West Sussex", "East Sussex"], "South and West Wales": ["South Wales", "Mid and West Wales"], "Cheshire and the North West": ["Cheshire", "Merseyside", "Greater Manchester", "Lancashire"]}
MORE = {"felpham": ("Felpham", 494900, 99700), "portchester": ("Portchester", 461800, 105100)}
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
norm = lambda s: re.sub(r"[^a-z]", "", s.lower())
FIRES = {r["frs"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data/official/chimney_fires.csv"), encoding="utf-8"))}; YEAR = list(next(iter(FIRES.values())))[-1]


def middle(rings):
    r = max(rings, key=lambda q: abs(sum(q[i][0] * q[i + 1][1] - q[i + 1][0] * q[i][1] for i in range(len(q) - 1)))); x0, y0, x1, y1 = poly_bbox([r]); best = None; seg = r[::max(1, len(r) // 150)]
    for i in range(1, 15):
        for j in range(1, 15):
            x, y = x0 + (x1 - x0) * i / 15, y0 + (y1 - y0) * j / 15
            if inside(x, y, [r]):
                d = min((x - a) ** 2 + (y - b) ** 2 for a, b in seg)
                if best is None or d > best[0]: best = (d, x, y)
    return best[1:] if best else ((x0 + x1) / 2, (y0 + y1) / 2)


def back(M, x, y): (e0, n0), (e1, n1) = (0, 0), (1000, 1000); (a, b), (c, d) = M.xy(e0, n0), M.xy(e1, n1); return (x - a) / (c - a) * 1000, (y - b) / (d - b) * 1000


Map.back = back


def fires(_):
    F = Data.get("fra"); by = {n_: g for n_, g in F.values()}; R = [{"n": k, "v": int(r[YEAR]), "g": by[FRA.get(k, k)]} for k, r in FIRES.items()]; out = {"kind": "fires", "top": [[r["n"], r["v"]] for r in sorted(R, key=lambda r: -r["v"])[:5]]}; yr = YEAR
    bb = poly_bbox([q for r in R for q in r["g"] if len(q) > 40])
    for kind, W, H, k in (("desk", 1440, 1180, 1.27), ("phone", 800, 1150, 2.0), ("share", 1200, 675, 1.6)):
        M = Map(bb, W, H, ST, k, {"desk": (.24, .02, .03, .03), "phone": (.02, .02, .02, .19), "share": (.42, .03, .02, .05)}[kind]); c = M.c; c.set_source_rgb(*rgb("#E3E6E3")); c.paint(); M.path(Data.get("land")); c.set_source_rgb(*rgb("#F4F4F0")); c.fill()
        for r in R: M.path(r["g"]); c.set_source_rgb(*rgb(shade(r["v"]))); c.fill_preserve(); c.set_line_width(1.1 * k); c.set_source_rgb(1, 1, 1); c.stroke()
        M.ink(); M._pins = ([], [], 0, {}, None, False); lw, lh = 40 * k * len(BINS) + 28 * k, 72 * k; lx, ly = 18 * k, H - lh - (30 * k if kind != "share" else 26 * k); M.take((lx, ly, lx + lw, ly + lh)); M.take((0, H - 22 * k, W, H))
        if kind == "share":
            y = 36 * k; F1 = font("arch8", 34 * k)
            for l in ("Chimney fires", "in England"): M.text(24 * k, y, l, F1, ST["ink"]); y += 40 * k
            M.text(24 * k, y + 8 * k, f"By fire and rescue service, {yr}", font("ss", 16 * k), ST["sub"])
        n_ = 0; lim = {"desk": 44, "phone": 16, "share": 12}[kind]
        for r in sorted(R, key=lambda r: -r["v"]):
            if n_ >= lim: break
            f = font("arch6", (11.8 if kind == "desk" else 11.5) * k); fv = font("arch8", (15.5 if kind == "desk" else 15) * k); nm = r["n"]; A = [nm] if len(nm) < 13 or kind == "desk" and len(nm) < 17 else (nm.replace(" and ", " and|").split("|") if " and " in nm else nm.rsplit(" ", 1)); w2, h2, _b = M.size(str(r["v"]), fv); lh2 = 14 * k; x0, y0 = M.xy(*middle(r["g"])); done = False
            for L in ([q for q in A if q], []):
                S_ = [M.size(q, f) for q in L]; w = max([q[0] for q in S_] + [w2]); h = lh2 * len(L) + h2 + 3 * k
                for dx, dy in ((0, 0), (9, 0), (-9, 0), (0, 9), (0, -9), (16, 5), (-16, 5), (16, -7), (-16, -7), (24, 0), (0, 17)):
                    x, y = x0 + dx * k, y0 + dy * k; b = (x - w / 2 - 2 * k, y - h / 2 - 1.5 * k, x + w / 2 + 2 * k, y + h / 2 + 1.5 * k)
                    if not M.free(b) or not inside(*M.back(x, y), r["g"]): continue
                    M.take(b); dark = r["v"] >= 40; halo = shade(r["v"]) if kind == "desk" else "#FFFFFF" if not dark else shade(r["v"]); ink = "#FFFFFF" if dark else ST["ink"]; M.text(x - w2 / 2, y - h / 2, str(r["v"]), fv, ink, halo, 2.2 * k); yy = y - h / 2 + h2 + 5 * k
                    for q, s_ in zip(L, S_): M.text(x - s_[0] / 2, yy, q, f, ink, halo, 2.2 * k); yy += lh2
                    done = True; n_ += bool(L); break
                if done or kind != "desk": break
        M.panel(lx, ly, lw, lh, a=.96, r=4); g = font("arch6", 13 * k); f = font("arch6", 11.5 * k); M.text(lx + 14 * k, ly + 12 * k, f"Chimney fires attended, {yr}", g, ST["ink"]); M.cairo_again(); c = M.c; bw = 40 * k
        for i, (a, b, col) in enumerate(BINS): c.rectangle(lx + 14 * k + i * bw, ly + 32 * k, bw, 14 * k); c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .2); c.set_line_width(.7 * k); c.stroke()
        M.ink()
        for i, (a, b, col) in enumerate(BINS):
            if i: q = M.size(str(a), f); M.text(lx + 14 * k + i * bw - q[0] / 2, ly + 51 * k, str(a), f, ST["sub"])
        M.credit(FRED); fn = {"desk": "assets/maps/chimney-fires-england-map.webp", "phone": "assets/maps/chimney-fires-england-map-phone.webp", "share": "assets/share/chimney-fires-england.jpg"}[kind]; M.save(os.path.join(SITE, fn), 86 if kind != "share" else 84); out[kind] = fn
    return "/chimney-fires-england", out


def towns_for(c, L):
    names_ = AREA.get(c, [c]); rg = county(*[n for n in names_ if n in Data.get("county")]); bb = poly_bbox(rg); mx, my = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2; T = collections.defaultdict(list); [T[norm(t[0])].append(t) for t in Data.get("names")["towns"]]; out = {}
    T["brighton"] = T["hove"] = T.get("brightonandhove", []); [T[k].append((v[0], "T", v[1] / 100, v[2] / 100)) for k, v in MORE.items() if not T.get(k)]; own = {norm(n) for n in names_ + [c]}
    for s in L:
        done = set()
        for t in s["towns"]:
            if norm(t) in own or not T.get(norm(t)): continue
            q = sorted(T[norm(t)], key=lambda q: (not inside(q[2] * 100, q[3] * 100, rg), math.hypot(q[2] * 100 - mx, q[3] * 100 - my)))[0]
            if math.hypot(q[2] * 100 - mx, q[3] * 100 - my) > math.hypot(bb[2] - bb[0], bb[3] - bb[1]) * .95 or q[0] in done: continue
            done.add(q[0]); o = out.setdefault(q[0], {"n": q[0], "e": q[2] * 100, "nn": q[3] * 100, "num": 0}); o["num"] += 1
    return rg, sorted(out.values(), key=lambda o: (-o["num"], o["n"]))


def sweeps(job):
    c, L = job; rg, T = towns_for(c, L); u = "/registered-chimney-sweeps-" + slug(c); out = {"kind": "county", "county": c, "n": len(L), "towns": [[t["n"], t["num"]] for t in T], "off": sum(not [q for q in x["towns"] if q != c and "Sussex" not in q] for x in L)}
    bb = list(poly_bbox(rg)); b2 = poly_bbox([[(t["e"], t["nn"]) for t in T]]) if T else bb; bb = (min(bb[0], b2[0]), min(bb[1], b2[1]), max(bb[2], b2[2]), max(bb[3], b2[3]))
    if c == "Cheshire and the North West": bb = (b2[0] - 22000, b2[1] - 22000, b2[2] + 22000, b2[3] + 22000)
    if c == "South and West Wales": bb = (bb[0], bb[1], bb[2], min(bb[3], b2[3] + 25000))
    for kind, W, H, z in (("desk", 1440, 680, 1.27), ("phone", 800, 760, 2.1), ("share", 1200, 675, 1.62)):
        M = Map(bb, W, H, ST, z, (.05, .07, .05, .08) if kind != "share" else (.40, .06, .04, .08)).base().rivers(1.0).focus(rg, .5, 1.6); mx = max([t["num"] for t in T] + [1]); M.ink(); R = [(9.5 + 9 * math.sqrt((t["num"] - 1) / max(mx - 1, 1))) * z * (.8 if kind == "phone" and len(T) > 14 else 1) for t in T]; P = M.apart([M.xy(t["e"], t["nn"]) for t in T], R) if T else []
        if kind == "share": ttl = "Registered\nchimney sweeps"; sub = f"{c}\n{len(L)} checked on the register"; M.title(ttl, sub, "tl", sb=30, ss=17, reserve_only=True)
        near = lambda x0, y0, x1, y1: any(x0 < x + r and x - r < x1 and y0 < y + r and y - r < y1 for (x, y), r in zip(P, R)); sc = "br" if not near(W * .7, H - 62 * z, W, H) else "bl" if not near(0, H - 62 * z, W * .3, H) else "tr"; M.scalebar(sc, reserve_only=True)
        for (x, y), r in zip(P, R): M.take((x - r, y - r, x + r, y + r))
        f = font("arch6", 12.8 * z); Q = []
        for t, (x, y), r in zip(T, P, R):
            w, h, b = M.size(t["n"], f)
            for tx, ty in M.spots(x, y, w, h, r + 4 * z):
                q = (tx - 2 * z, ty - 2 * z, tx + w + 2 * z, ty + h + 2 * z)
                if M.free(q): M.take(q); Q.append((tx, ty, t["n"], b)); break
        M.towns_on = [t["n"] for t in T]; M.towns(want=(6 if T else 14) if kind == "desk" else 3 if T else 8, area=rg, faint=bool(T)); M.towns(want=5 if kind == "desk" else 2, faint=True, minbig=30000); M.cairo_again(); C = M.c
        for t, (x, y), r in zip(T, P, R): C.arc(x, y, r, 0, 7); C.set_source_rgba(*rgb("#9E3520", .95)); C.fill_preserve(); C.set_line_width(1.7 * z); C.set_source_rgb(1, 1, 1); C.stroke()
        M.ink()
        for t, (x, y), r in zip(T, P, R): g = font("arch8", r * 1.12 if t["num"] < 10 else r * .98); w, h, b = M.size(str(t["num"]), g); M.text(x - w / 2, y - h / 2, str(t["num"]), g, "#FFFFFF")
        for tx, ty, n_, b in Q: M.text(tx, ty, n_, f, ST["ink"], ST["halo"], 2.4 * z, b)
        if kind == "share": M.title(ttl, sub, "tl", sb=30, ss=17)
        M.scalebar(sc); M.credit(CRED); key = u.strip("/"); fn = {"desk": f"assets/maps/{key}-map.webp", "phone": f"assets/maps/{key}-map-phone.webp", "share": f"assets/share/{key}.jpg"}[kind]; M.save(os.path.join(SITE, fn), {"desk": 74, "phone": 71, "share": 78}[kind]); out[kind] = fn
    return u, out


SCOT = {"Dollar": (296300, 697800), "Carnoustie": (356300, 734600), "Skye and Lochalsh": (160000, 827000)}      # where the three Scottish sweeps say they work
CITY = {"Edinburgh": (325800, 673900), "Glasgow": (259000, 665400), "Aberdeen": (394200, 806300), "Inverness": (266700, 845300), "Dundee": (340200, 730200), "Perth": (311800, 723600)}


def scotland(n):
    """Drawn flat: the height data stops at the border."""
    u = "/registered-chimney-sweeps-scotland"; out = {"kind": "county", "county": "Scotland", "n": n, "towns": [[t, 1] for t in SCOT]}
    for kind, W, H, z in (("desk", 1440, 680, 1.27), ("phone", 800, 820, 2.1), ("share", 1200, 675, 1.62)):
        M = Map((105000, 600000, 425000, 920000), W, H, ST, z, (.03, .03, .03, .03) if kind != "share" else (.36, .02, .03, .02)); M.Nt = 760000 + (H * (1 - (.05 if kind == "phone" else .04)) / 2) / M.k; c = M.c; c.set_source_rgb(*rgb(ST["sea"])); c.paint(); M.path(Data.get("land"))
        for w, col in ST["shore"]: c.set_source_rgb(*rgb(col)); c.set_line_width(w * z * 2); c.stroke_preserve()
        c.set_source_rgb(*rgb("#F4F2E9")); c.fill_preserve(); c.set_source_rgb(*rgb(ST["coast"])); c.set_line_width(1.1 * z); c.stroke(); M.ink(); M._pins = ([], [], 0, {}, None, False)
        if kind == "share": M.title("Registered\nchimney sweeps", f"Scotland\n{n} checked on the register", "tl", sb=30, ss=17, reserve_only=True)
        f, g, R = font("arch6", 14 * z), font("arch6", 11.5 * z), 9 * z
        for t, p in SCOT.items():
            x, y = M.xy(*p); M.take((x - R, y - R, x + R, y + R))
        for t, p in SCOT.items():
            x, y = M.xy(*p); w, h, b = M.size(t, f)
            for tx, ty in M.spots(x, y, w, h, R + 4 * z):
                q = (tx - 2 * z, ty - 2 * z, tx + w + 2 * z, ty + h + 2 * z)
                if M.free(q): M.take(q); M.text(tx, ty, t, f, ST["ink"], ST["halo"], 2.4 * z, b); break
        for t, p in CITY.items():
            x, y = M.xy(*p); w, h, b = M.size(t, g); r = 2.6 * z
            if not M.free((x - r, y - r, x + r, y + r)): continue
            for tx, ty in M.spots(x, y, w, h, 6 * z):
                q = (tx - 2 * z, ty - 2 * z, tx + w + 2 * z, ty + h + 2 * z)
                if M.free(q): M.take(q); M.text(tx, ty, t, g, ST["town2"], ST["halo"], 2 * z, b); M.cairo_again(); M.c.arc(x, y, r, 0, 7); M.c.set_source_rgb(1, 1, 1); M.c.fill_preserve(); M.c.set_line_width(1.1 * z); M.c.set_source_rgb(*rgb(ST["town2"])); M.c.stroke(); M.ink(); break
        M.cairo_again()
        for t, p in SCOT.items(): x, y = M.xy(*p); M.c.arc(x, y, R, 0, 7); M.c.set_source_rgb(*rgb("#9E3520")); M.c.fill_preserve(); M.c.set_line_width(1.7 * z); M.c.set_source_rgb(1, 1, 1); M.c.stroke()
        M.ink()
        if kind == "share": M.title("Registered\nchimney sweeps", f"Scotland\n{n} checked on the register", "tl", sb=30, ss=17)
        M.scalebar("br"); M.credit(CRED); key = u.strip("/"); fn = {"desk": f"assets/maps/{key}-map.webp", "phone": f"assets/maps/{key}-map-phone.webp", "share": f"assets/share/{key}.jpg"}[kind]; M.save(os.path.join(SITE, fn), 82); out[kind] = fn
    return u, out


if __name__ == "__main__":
    d = json.load(open(os.path.join(ROOT, "data/sweeps.json"), encoding="utf-8")); L = d if isinstance(d, list) else d["sweeps"]; G = collections.defaultdict(list); [G[x["county"]].append(x) for x in L]
    J = [(c, v) for c, v in G.items() if len(v) >= 3 and c not in ("Scotland", "Northern Ireland")]
    p = os.path.join(ROOT, "data/pictures.json"); man = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}; u, o = fires(0); man[u] = o; u, o = scotland(len(G["Scotland"])); man[u] = o
    with Pool(2) as q:
        for u, o in q.imap_unordered(sweeps, J): man[u] = o; print(u, o["n"], o["towns"][:4])
    json.dump(man, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True); print(len(man), "entries")
