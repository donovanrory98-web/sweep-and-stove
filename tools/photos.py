"""Credited photographs from Wikimedia Commons, placed at build time (netlify.toml runs this last).

In a page, <!--photo:SLOT:KIND--> marks where a photo goes. KIND is hero (beside a headline), wide (a banner
under a page heading) or side (in a column). data/photos.json lists each SLOT: the file on Commons, its
original size, the author and licence as Commons shows them, a short factual caption and alt text.
Each build downloads a 1280px copy into site/assets/photos/ with an identifying User-Agent (Wikimedia's
rule) and Netlify's image CDN serves the sizes. If a download fails the marker is simply dropped, so a
page never shows a broken picture. The credit sits under every photo. Nothing here is committed."""
import glob, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commons import urls, fetch, credit_html, cdn  # noqa: E402

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = os.path.join(ROOT, "site")
E = lambda s: html.escape(str(s), quote=True)
CFG = json.load(open(os.path.join(ROOT, "data", "photos.json"), encoding="utf-8"))
P = {k: v for k, v in CFG.items() if not k.startswith("_")}
SIZES = {"hero": "(max-width: 900px) 100vw, 560px", "wide": "(max-width: 1100px) 100vw, 1080px", "side": "(max-width: 900px) 100vw, 440px"}
MARK = re.compile(r"<!--photo:([a-z0-9-]+):(hero|wide|side)-->")

used = set()
for p in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
    used.update(m.group(1) for m in MARK.finditer(open(p, encoding="utf-8").read()))
have = {}
for slot in sorted(used & set(P)):
    p = P[slot]
    if fetch(urls(p["file"], p["w"], 1280), os.path.join(SITE, "assets", "photos", slot + ".jpg"), CFG["_ua"]):
        W = min(p["w"], 1280)
        have[slot] = dict(p, path=f"/assets/photos/{slot}.jpg", W=W, H=round(W * p["h"] / p["w"]))


def figure(slot, kind):
    s = have[slot]
    ws = [w for w in (480, 800, 1280) if w <= s["W"]] or [s["W"]]
    srcset = ", ".join(f'{cdn(s["path"], w)} {w}w' for w in ws)
    load = ' fetchpriority="high"' if kind == "hero" else ' loading="lazy" decoding="async"'
    return (f'<figure class="photo photo-{kind}"><img src="{cdn(s["path"], ws[-1])}" srcset="{srcset}" sizes="{SIZES[kind]}" '
            f'alt="{E(s["alt"])}" width="{s["W"]}" height="{s["H"]}"{load}>'
            f'<figcaption>{E(s["caption"])}. {credit_html(s, E)}.</figcaption></figure>')


changed = 0
for p in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True):
    h0 = open(p, encoding="utf-8").read()
    h = MARK.sub(lambda m: figure(m.group(1), m.group(2)) if m.group(1) in have else "", h0)
    if h != h0:
        open(p, "w", encoding="utf-8").write(h); changed += 1
CSS = """
/* photos:start */
.photo{margin:0;min-width:0}
.photo img{display:block;width:100%;height:auto;object-fit:cover;border-radius:3px}
.photo figcaption{font-size:.74rem;line-height:1.45;opacity:.78;margin-top:7px}
.photo figcaption a{color:inherit;text-decoration:underline;text-underline-offset:2px}
.photo-hero img{aspect-ratio:4/3}
.photo-wide{margin:6px 0 30px}.photo-wide img{aspect-ratio:5/2;max-height:440px}
.photo-side img{aspect-ratio:4/3}
.hero-grid{display:grid;gap:clamp(22px,4vw,52px);align-items:center}
@media (min-width:900px){.hero-grid{grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr)}}
/* photos:end */
"""
css = os.path.join(SITE, CFG["_css"])
c = open(css, encoding="utf-8").read()
if "/* photos:start */" not in c:
    open(css, "a", encoding="utf-8").write(CSS)
print(f"photos: {len(have)} of {len(used)} placed photos downloaded, {changed} pages updated")
