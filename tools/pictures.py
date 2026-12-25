"""Puts Sweep & Stove's drawings and maps on the pages, gives every page its own share picture and lists them in the sitemap.
Runs on every deploy after photos.py and before clean_urls.py. Pictures are made by tools/maps.py and tools/drawings.py. Safe to run twice."""
import glob, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from picturelib import *
S = Site(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "https://www.sweepandstove.co.uk", "Sweep & Stove")
text = lambda x: re.sub(r"\s+", " ", html.unescape(TAG.sub("", x))).strip()
AND = lambda L: L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]
OFTEN = "Advice from West Sussex Fire &amp; Rescue Service. HETAS advises at least twice a year for wood or house coal and at least once a year for smokeless fuel, ideally just before the heating season and after a long time unused."


def after(t, pat, tag):
    x = re.search(pat, t); return end_tag(t, x.start(), tag) if x else -1


def put(t, i, f): return t[:i] + f + t[i:] if i > 0 and f else t


def drawing(u, m, cap="", first=False, cls="", key=""):
    f = S.figure(u, m, m["alt"], cap or m.get("cap", ""), first, cls=cls, links=False, credit="").replace(" <small></small>", "").replace("<figcaption></figcaption>", "")
    return f.replace("</figure>", key + "</figure>") if key else f


def keylist(m, cls=""):
    return f'<ol class="hkey{cls}">' + "".join(f'<li>{f"<a href={chr(34)}{h}{chr(34)}>{esc(a)}</a>" if h else f"<b>{esc(a)}</b>"} {esc(b)}</li>' for a, b, h in m["key"]) + "</ol>"


def page(u, t):
    m = S.man.get(u); home = S.man["/"]; H = text(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1))
    if u == "/": t = t.replace("<!--pic:slot-->", "<!--pic:slot-->" + drawing(u, home, first=True, cls="hhouse", key=keylist(home)), 1); return S.head(u, t, "/" + home["share"], home["alt"])
    if not m: return S.head(u, t, "/" + home["share"], home["alt"])
    alt = m.get("alt") or H
    if m["kind"] == "fires":
        T = m["top"]; alt = f"Map of chimney fires attended by each fire and rescue service in England in 2025/26. {T[0][0]} had the most, {T[0][1]}, then " + AND([f"{a} {b}" for a, b in T[1:4]])
        t = put(t, after(t, r'<div class="page-head">', "div"), S.figure(u, m, alt, "Chimney fires each fire and rescue service attended in 2025/26. The table below has every year since 2019/20.", True, links=False, credit="Contains OS and ONS data © Crown copyright and database right 2026."))
    elif m["kind"] == "county":
        T, c, n = m["towns"], m["county"], m["n"]
        if T:
            alt = f"Map of {'the ' if c.startswith('North') else ''}{c} showing the places its {n} registered chimney sweeps cover: " + AND([a + (f" {b}" if any(q > 1 for _, q in T) else "") for a, b in T[:7]]) + (f", and {len(T) - 7} more" if len(T) > 7 else "")
            cap = ("Each circle shows how many of these sweeps name that town." if c != "Scotland" else "Where these three sweeps say they work.") + " If yours isn't marked, one nearby may still come to you: ask."
            if m.get("off"): cap += f" {m['off']} more cover{'s' if m['off'] == 1 else ''} the county without naming towns."
        else: alt = f"Map of {c}, the area its {n} registered chimney sweeps cover"; cap = f"These sweeps name {esc(c)} as a whole, or a part of it, and not single towns."
        t = put(t, after(t, r'<div class="page-head">', "div"), S.figure(u, m, alt, cap, True, links=False))
    elif m.get("desk"):
        if "how-often" in u:
            t = t.replace("<!--pic:often-->", "<!--pic:often-->" + drawing(u, m, OFTEN), 1); p = S.man[u + "#parts"]; x = re.search(r"<h2>Why it matters</h2><p>.*?</p>", t, re.S)
            if x: t = put(t, x.end(), drawing(u, p, key=keylist(p, " ponly")))
        elif "calendar" in u: x = re.search(r"<h2>The sweeping year</h2><p>.*?</p>", t, re.S); t = put(t, x.end() if x else -1, drawing(u, m))
        elif "registers" in u: i = t.find("<h2>How to check a sweep in two minutes</h2>"); j = t.find('<ol class="steps">', i); t = put(t, end_tag(t, j, "ol") if 0 < i < j else -1, drawing(u, m))
        else: t = put(t, after(t, r'<ol class="steps">', "ol"), drawing(u, m))
    return S.head(u, t, "/" + m["share"], alt)


def main():
    n = 0
    for loc in re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(S.site, "sitemap.xml"), encoding="utf-8").read()):
        u = re.sub(r"/index$", "/", re.sub(r"\.html$", "", loc.replace(S.base, ""))) or "/"; f = S.file(u)
        if not f: continue
        t = page(u, S.undo(open(f, encoding="utf-8").read())); open(f, "w", encoding="utf-8").write(t); n += 1
    # a sweep's own page borrows its county's share picture, so a link to it looks right in WhatsApp
    home = S.man["/"]
    for f in glob.glob(os.path.join(S.site, "sweeps", "*.html")) + [os.path.join(S.site, q + ".html") for q in ("privacy", "terms", "404", "thanks")]:
        u = "/" + os.path.relpath(f, S.site)[:-5]; t = S.undo(open(f, encoding="utf-8").read())
        if S.base + u in S.pics: continue
        x = re.search(r'(registered-chimney-sweeps-[a-z-]+)(?:\.html)?">([^<]+)<', (re.findall(r'<nav class="crumbs".*?</nav>', t, re.S) or [""])[0]); m = S.man.get("/" + x.group(1)) if x else None
        open(f, "w", encoding="utf-8").write(S.head(u, t, "/" + (m or home)["share"], f"Registered chimney sweeps in {html.unescape(x.group(2))}" if m else home["alt"], large=False))
    print(f"pictures: {n} pages, {S.sitemap()} different pictures in the sitemap")


if __name__ == "__main__": main()
