"""Sweep & Stove: build the static site from data/. Safe to re-run.
Rules: only sweeps listed on a recognised register (HETAS, NACS, APICS, ...); facts only from the
register, the business itself, or official statistics (named and dated on the page); never a home address.

Page rules (index gate, 17 Dec 2026):
- No town pages. Towns are listed on the county page; old town URLs 301 to the county page (site/_redirects).
- A county page exists only when 3 or more sweeps cover it, and it carries area data (fire service figures, Census heating).
- A sweep's own page is indexed only once the sweep has confirmed its details to us in writing ("confirmed" field
  with a date). Until then it is built with noindex,follow and left out of the sitemap.
- No FAQ markup (Google retired FAQ rich results in 2026). No placeholder text."""
import csv, datetime, html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.path.join(ROOT, "site")
D = json.load(open(os.path.join(ROOT, "data", "sweeps.json"), encoding="utf-8"))
CHECKED = D["checked"]; S = D["sweeps"]; REG = D["registers"]
REGS = {r["id"]: r for r in REG}
BASE = "https://www.sweepandstove.co.uk"
TODAY = datetime.date.today()
e = lambda s: html.escape(str(s), quote=True)
slugify = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and")).strip("-")
for x in S:
    x["slug"] = slugify(x["name"]); x.setdefault("county", "Sussex")

# Christmas note: set XMAS = False in January (the 6 Jan task does this). It also hides itself after 24 Dec.
XMAS = True
SHOW_XMAS = XMAS and (TODAY.month == 12 and TODAY.day <= 24)

# ---------- official data ----------
FIRES = {r["frs"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "official", "chimney_fires.csv"), encoding="utf-8"))}
FIRE_META = json.load(open(os.path.join(ROOT, "data", "official", "chimney_fires_meta.json"), encoding="utf-8"))
YEARS = ["2019/20", "2020/21", "2021/22", "2022/23", "2023/24", "2024/25", "2025/26"]
HEAT = list(csv.DictReader(open(os.path.join(ROOT, "data", "official", "census_heating_by_council.csv"), encoding="utf-8")))
HEAT_BY = {r["code"]: r for r in HEAT}

# Which fire and rescue service covers each county we group by, and which councils make up the county
# (ceremonial county, built from districts and unitary councils, Census 2021 codes).
COUNTY_FRS = {"Sussex": ["East Sussex", "West Sussex"], "Devon": ["Devon and Somerset"], "Somerset": ["Devon and Somerset"],
              "Cornwall": ["Cornwall"], "Gloucestershire": ["Gloucestershire"], "Surrey": ["Surrey"],
              "Hampshire": ["Hampshire and Isle of Wight"], "Dorset": ["Dorset and Wiltshire"], "Wiltshire": ["Dorset and Wiltshire"],
              "Suffolk": ["Suffolk"], "Derbyshire": ["Derbyshire"], "Essex": ["Essex"], "London": ["Greater London"],
              "Oxfordshire": ["Oxfordshire"], "Berkshire": ["Berkshire"], "Norfolk": ["Norfolk"], "Kent": ["Kent"], "Cheshire and the North West": ["Cheshire", "Greater Manchester", "Merseyside"], "Staffordshire": ["Staffordshire"]}
FRS_LABEL = {"Devon and Somerset": "Devon and Somerset Fire and Rescue Service", "Dorset and Wiltshire": "Dorset and Wiltshire Fire and Rescue Service",
             "Hampshire and Isle of Wight": "Hampshire and Isle of Wight Fire and Rescue Service", "Greater London": "London Fire Brigade"}
def frs_name(f): return FRS_LABEL.get(f, f + " Fire and Rescue Service")
def county_codes(c):
    by = lambda cond: [r["code"] for r in HEAT if cond(r)]
    if c == "Sussex": return by(lambda r: r["county"] in ("East Sussex", "West Sussex") or r["name"] == "Brighton and Hove")
    if c == "Devon": return by(lambda r: r["county"] == "Devon" or r["name"] in ("Plymouth", "Torbay"))
    if c == "Somerset": return by(lambda r: r["name"] in ("Somerset", "North Somerset", "Bath and North East Somerset"))
    if c == "Cornwall": return by(lambda r: r["name"] == "Cornwall")
    if c == "Gloucestershire": return by(lambda r: r["county"] == "Gloucestershire" or r["name"] == "South Gloucestershire")
    if c == "Hampshire": return by(lambda r: r["county"] == "Hampshire" or r["name"] in ("Southampton", "Portsmouth"))
    if c == "Dorset": return by(lambda r: r["name"] in ("Dorset", "Bournemouth, Christchurch and Poole"))
    if c == "Wiltshire": return by(lambda r: r["name"] in ("Wiltshire", "Swindon"))
    if c == "South and West Wales": return by(lambda r: r["name"] in ("Swansea", "Neath Port Talbot", "Carmarthenshire", "Pembrokeshire", "Ceredigion", "Powys", "Monmouthshire", "Bridgend"))
    if c in ("Surrey", "Suffolk", "Derbyshire", "Essex", "Norfolk", "Kent", "Oxfordshire"): return by(lambda r: r["county"] == c)
    return []
def heat_share(codes, cols):
    hh = sum(int(HEAT_BY[c]["households21"]) for c in codes)
    n = sum(int(HEAT_BY[c]["households21"]) * sum(float(HEAT_BY[c][k]) for k in cols) / 100 for c in codes)
    return hh, (100 * n / hh if hh else 0)
ENGLAND = [r["code"] for r in HEAT if r["code"].startswith("E")]
ENG_SOLID = heat_share(ENGLAND, ["wood", "solid"])[1]
ENG_NONE = heat_share(ENGLAND, ["none"])[1]
ENG_OIL = heat_share(ENGLAND, ["oil"])[1]
def fires_for(c):
    rows = [FIRES[f] for f in COUNTY_FRS.get(c, []) if f in FIRES]
    if not rows: return None
    return {y: sum(int(r[y]) for r in rows) for y in YEARS}

# ---------- services: what each sweep lists, grouped into the questions people ask ----------
SERV = [("CCTV", ("cctv", "camera")), ("Nest removal", ("nest",)), ("Cowls and bird guards", ("cowl", "guard", "cage", "caps", "pots")),
        ("Stove servicing", ("stove servic", "stove maint", "servicing and maint", "service and maint", "stove repair", "multi-fuel stove servicing")),
        ("Smoke or draught test", ("smoke test", "smoke testing", "draught", "smoke evacuation", "flue integrity")),
        ("Fits stoves or liners", ("install", "lining", "liner"))]
def offers(x, keys): return any(k in s.lower() for s in x["services"] for k in keys)

# ---------- places ----------
EAST = {"Brighton", "Hove", "Lewes", "Uckfield", "Ringmer", "Eastbourne", "Hastings"}
COUNTY_WORDS = {"East Sussex", "West Sussex", "Sussex"}
def towns_of(x):
    t = [w for w in x.get("towns", []) if w not in COUNTY_WORDS]
    if "East Sussex" in x.get("towns", []): t += [w for w in EAST if w not in t]
    return t
COUNTIES = {}
for x in S: COUNTIES.setdefault(x["county"], []).append(x)
HUB = {c: ("registered-chimney-sweeps-sussex.html" if c == "Sussex" else f"registered-chimney-sweeps-{slugify(c)}.html") for c in COUNTIES if len(COUNTIES[c]) >= 3}
ALL_TOWNS = sorted({t for x in S for t in towns_of(x)})
def hub_of(c): return HUB.get(c)

NAV = [("index.html#counties", "Find a sweep"), ("when-is-my-chimney-sweep-due.html", "Sweep date calculator"), ("chimney-fires-england.html", "Chimney fire figures"), ("guides/how-often-should-you-sweep-your-chimney.html", "How often"),
       ("guides/which-chimney-sweep.html", "Choosing a sweep"), ("guides/chimney-sweep-registers-explained.html", "Registers"), ("chimney-sweeping-calendar.html", "When to book"), ("list-your-business.html", "For sweeps")]
LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M11 3h10v8l5 4v14H6V15l5-4z"/><path class="ember" d="M16 18c3 2.6 3.6 5.4 1.6 7.4-1 1-2.6 1.1-3.6.2-1.3-1.2-1-3 .3-4.2.2 1 .9 1.6 1.6 1.4.9-.3 1-2.4.1-4.8z"/></svg>'
REG_ICON = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M6 0l1.6 1.2 2-.1.6 1.9 1.6 1.2-.7 1.8.7 1.8-1.6 1.2-.6 1.9-2-.1L6 12l-1.6-1.2-2 .1-.6-1.9L.2 7.8.9 6 .2 4.2l1.6-1.2.6-1.9 2 .1z"/></svg>'
LATEST = (lambda d: f'{d.day} {d:%B %Y}')(max(datetime.datetime.strptime(x.get('checked', CHECKED), '%d %B %Y').date() for x in S))
LAST_ISO = max(datetime.datetime.strptime(x.get("checked", CHECKED), "%d %B %Y").date() for x in S).isoformat()

def page(path, title, desc, body, ld=None, index=True):
    up = "../" * path.count("/")
    nav = "".join(f'<li><a href="{up}{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a></li>' for h, t in NAV)
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    canon = BASE + "/" + ("" if path == "index.html" else path.replace("guides/index.html", "guides/"))
    robots = "" if index else '<meta name="robots" content="noindex,follow">\n'
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Sweep &amp; Stove">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:locale" content="en_GB"><meta name="theme-color" content="#232629">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="{up}assets/fonts/archivo-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css">
{lds}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="wrap head-in">
<a class="logo" href="{up or './'}">{LOGO}Sweep <span>&amp;</span> Stove</a>
<nav aria-label="Main"><ul>{nav}</ul></nav>
</div><div class="checkbar"><div class="wrap">Every sweep here is on a recognised register, and we read each entry ourselves. Latest check: {LATEST}.</div></div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap foot-in">
<div><a class="logo" href="{up or './'}">{LOGO}Sweep <span>&amp;</span> Stove</a><p>An independent guide to registered chimney sweeps in the UK. We list a sweep only when we have found it on a recognised register, we date every check, and we name the source of every figure.</p></div>
<div><h2>Find a sweep</h2><ul>{"".join(f'<li><a href="{up}{v}">{e(c)}</a></li>' for c, v in sorted(HUB.items()))}</ul></div>
<div><h2>Guides and figures</h2><ul><li><a href="{up}when-is-my-chimney-sweep-due.html">When is my sweep due?</a></li><li><a href="{up}chimney-fires-england.html">Chimney fires by fire service</a></li><li><a href="{up}guides/how-often-should-you-sweep-your-chimney.html">How often to sweep</a></li><li><a href="{up}guides/chimney-sweep-registers-explained.html">Sweep registers explained</a></li><li><a href="{up}guides/what-is-a-chimney-sweep-certificate.html">Sweep certificates</a></li><li><a href="{up}guides/chimney-fire-what-to-do.html">If your chimney catches fire</a></li><li><a href="{up}chimney-sweeping-calendar.html">When to book a sweep</a></li></ul></div>
<div><h2>Sweep &amp; Stove</h2><ul><li><a href="{up}about.html">How we check</a></li><li><a href="{up}list-your-business.html">List your business</a></li><li><a href="{up}privacy.html">Privacy notice</a></li><li><a href="{up}terms.html">Terms of use</a></li></ul></div>
</div><div class="wrap foot-base"><span>&copy; 2026 Sweep &amp; Stove</span><span>Registers checked {LATEST}</span></div></footer>
</body>
</html>
"""
def write(path, s):
    full = os.path.join(SITE, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(s)
INDEXED = []
def emit(path, *a, index=True, **k):
    write(path, page(path, *a, index=index, **k))
    if index: INDEXED.append(path)

# ---------- shared pieces ----------
FREQ = [("Wood", 4, "Quarterly while in use"), ("Bituminous coal", 2, "Twice a year"), ("Smokeless fuel", 1, "Once a year"),
        ("Oil", 1, "Once a year"), ("Gas", 1, "Once a year, if the flue is designed for sweeping")]
def chart():
    rows = "".join(f'<li><span class="f-name">{e(n)}</span><span class="f-bar" aria-hidden="true">{"<i></i>" * t}</span><span class="f-text">{e(x)}</span></li>' for n, t, x in FREQ)
    return (f'<figure class="chart"><figcaption>How often to have your chimney swept, by fuel</figcaption><ol class="freq-list">{rows}</ol>'
            '<p class="src">Advice from West Sussex Fire &amp; Rescue Service. HETAS advises at least twice a year for wood or house coal and at least once a year for smokeless fuel, ideally just before the heating season and after a long time unused.</p></figure>')
FIRE = ["Get everyone out of the room and shut the door.", "Call 999 and ask for the fire service, even if the fire seems to be under control.",
        "If it's safe and you have time, shut down a stove's air vents as far as they go.", "Move furniture and rugs away from the fireplace.",
        "Feel the chimney breast in other rooms for heat, and keep the way to the loft clear for firefighters."]
def bars(series, hi_last=True):
    top = max(series.values()) or 1
    items = list(series.items())
    return '<ol class="bars">' + "".join(
        f'<li class="{"hi" if hi_last and i == len(items) - 1 else ""}"><span>{e(k)}</span><span class="b" aria-hidden="true"><i style="width:{100 * v / top:.1f}%"></i></span><span class="v">{v:,}</span></li>'
        for i, (k, v) in enumerate(items)) + '</ol>'
def pct(a, b): return (b - a) / a * 100 if a else 0
FIRE_SRC = (f'<p class="src">Source: <a href="{e(FIRE_META["url"])}" rel="noopener">MHCLG fire and rescue incident statistics, table FIRE0102</a>, published {e(FIRE_META["published"])}. '
            'Financial years, April to March. Chimney fires are recorded separately from other fires.</p>')
CENSUS_SRC = 'Census 2021, table TS046 (ONS)'
def card(x, up=""):
    r = REGS[x["register"]]
    serv = "".join(f"<li>{e(v)}</li>" for v in x["services"][:6])
    return (f'<article class="card"><span class="reg">{REG_ICON}{e(r["short"])} register</span><h3><a href="{up}sweeps/{x["slug"]}.html">{e(x["name"])}</a></h3>'
            f'<p class="where">Covers {e(x["covers"])}</p><ul>{serv}</ul>'
            f'<p class="src">On the <a href="{e(x["source"])}" rel="noopener">{e(r["short"])} register</a>, checked {e(x.get("checked", CHECKED))}.</p></article>')
def matrix(group):
    head = "".join(f'<th scope="col">{e(n)}</th>' for n, _ in SERV)
    rows = "".join(f'<tr><th scope="row"><a href="sweeps/{x["slug"]}.html">{e(x["name"])}</a></th><td>{e(REGS[x["register"]]["short"])}</td>'
                   + "".join('<td class="y">Listed</td>' if offers(x, k) else '<td class="no">&ndash;</td>' for _, k in SERV) + '</tr>' for x in group)
    return (f'<div class="table-wrap"><table><caption class="note" style="caption-side:bottom;text-align:left;padding:.6rem .75rem">What each sweep lists on its register entry or website. A dash means the service isn\'t listed there, not that the sweep doesn\'t offer it: ask them.</caption>'
            f'<thead><tr><th scope="col">Sweep</th><th scope="col">Register</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>')

# ---------- home ----------
order = sorted(COUNTIES, key=lambda c: (-len(COUNTIES[c]), c))
def county_li(c):
    n = len(COUNTIES[c]); link = hub_of(c)
    label = f'<a href="{link}">{e(c)}</a>' if link else f'<a href="#all">{e(c)}</a>'
    return f'<li>{label}<span>{n} sweep{"s" if n != 1 else ""}</span></li>'
eng = {y: int(FIRE_META["england_by_year"][y]) for y in YEARS}
q = FIRE_META["quarters_2023_24_to_2025_26"]; winter = (q["Oct-Dec"] + q["Jan-Mar"]) / sum(q.values()) * 100
regs_count = {r["id"]: sum(x["register"] == r["id"] for x in S) for r in REG}
cert = (f'<figure class="cert" aria-label="What we have checked so far"><svg class="seal" viewBox="0 0 72 72" aria-hidden="true"><circle cx="36" cy="36" r="33"/><circle cx="36" cy="36" r="27"/>'
        '<path id="sealpath" d="M36 13a23 23 0 1 1 0 46a23 23 0 1 1 0-46" fill="none"/><text><textPath href="#sealpath" textLength="142" lengthAdjust="spacingAndGlyphs">REGISTER CHECKED · SWEEP &amp; STOVE ·</textPath></text>'
        '<g transform="translate(26 25) scale(.62)" fill="#8C6D2C"><path d="M11 3h10v8l5 4v14H6V15l5-4z"/></g></svg>'
        '<p class="cert-title">Record of checks</p><dl>'
        f'<div><dt>Sweeps on file</dt><dd class="num">{len(S)}</dd></div>'
        f'<div><dt>Counties</dt><dd class="num">{len(COUNTIES)}</dd></div>'
        f'<div><dt>Registers read</dt><dd>{", ".join(f"{REGS[k]["short"]} ({v})" for k, v in regs_count.items() if v)}</dd></div>'
        f'<div><dt>Last checked</dt><dd class="hand">{e(LATEST)}</dd></div></dl>'
        '<figcaption>We add a sweep only after reading its entry on the register ourselves.</figcaption></figure>')
home = f"""<section class="hero"><div class="wrap hero-grid">
<div><h1>Find a registered chimney sweep, checked one by one</h1>
<p class="lede">Every sweep on Sweep &amp; Stove appears on HETAS, NACS or APICS, and we've read each register entry ourselves. Pick your county to compare who covers you and what each one lists.</p>
{'<p class="lede" style="margin-top:.8rem">Want a fire on Christmas Day? Sweeps fill up in the last fortnight of December, so book now.</p>' if SHOW_XMAS else ''}
<div class="hero-ctas"><a class="btn" href="#counties">Find a sweep by county</a><a class="btn ghost" href="chimney-fires-england.html">Chimney fires near you</a></div>
<p class="record">{len(S)} sweeps on file in {len(COUNTIES)} counties, each read on its register: {", ".join(f"{REGS[k]['short']} {v}" for k, v in regs_count.items() if v)}. Last checked {e(LATEST)}.</p></div>
<!--photo:chimneys:hero-->
</div></section>

<section class="block" id="counties"><div class="wrap">
<div class="sec-head"><h2>Registered sweeps by county</h2><p>Counties with three or more sweeps have their own page, with a comparison table and local fire figures.</p></div>
<ul class="counties">{"".join(county_li(c) for c in order)}</ul>
</div></section>

<section class="block"><div class="wrap two">
<div class="flow"><h2>Chimney fires in England have nearly halved since 2019</h2>
<p>Fire and rescue services attended <b class="num">{eng["2025/26"]:,}</b> chimney fires in 2025/26, down from <b class="num">{eng["2019/20"]:,}</b> in 2019/20. {winter:.0f}% of chimney fires in the last three years happened between October and March.</p>
<p>A swept chimney is the simplest way to avoid one. See the figures for <a href="chimney-fires-england.html">every fire and rescue service in England</a>.</p></div>
<figure class="chart"><figcaption>Chimney fires attended in England, by year</figcaption>{bars(eng)}{FIRE_SRC}</figure>
</div></section>

<section class="block"><div class="wrap two">
<div class="flow"><h2>How often should you sweep?</h2><p>It depends on what you burn. Wood and house coal leave the most soot and tar, so they need sweeping most often. Book just before the heating season, and again mid-winter if a wood burner is in daily use.</p><p><a class="btn" href="when-is-my-chimney-sweep-due.html">Work out when yours is due</a></p><p><a href="guides/how-often-should-you-sweep-your-chimney.html">How often to sweep, by fuel</a></p></div>
{chart()}
</div></section>

<section class="block" id="all"><div class="wrap">
<div class="sec-head"><h2>Every sweep we've checked</h2><p>{len(S)} sweeps across {len(COUNTIES)} counties, shown here until three sweeps cover a county and it gets its own page.</p></div>
{"".join(f'<h3 style="margin:1.6rem 0 .8rem">{e(c)}</h3><div class="cards">' + "".join(card(x) for x in COUNTIES[c]) + '</div>' for c in order if not hub_of(c))}
</div></section>

<section class="block"><div class="wrap two">
<div class="flow"><h2>What a proper sweep leaves you with</h2><p>A registered sweep gives you a certificate on the day: the date, the appliance and fuel, and when the next sweep is due. NACS members must issue one for every chimney they clean. Keep it with your home paperwork.</p><p><a href="guides/what-is-a-chimney-sweep-certificate.html">What a certificate does and doesn't promise</a></p></div>
<div class="flow"><h2>Check any sweep yourself</h2><div class="table-wrap"><table><thead><tr><th scope="col">Register</th><th scope="col">What it means</th></tr></thead><tbody>{"".join(f'<tr><th scope="row"><a href="{e(r["url"])}" rel="noopener">{e(r["short"])}</a></th><td>{e(r["what"])}</td></tr>' for r in REG)}</tbody></table></div><p><a href="guides/chimney-sweep-registers-explained.html">How the registers differ</a></p></div>
</div></section>

<section class="fire"><div class="wrap fire-in"><div><h2>If your chimney catches fire</h2><p>Advice from West Sussex Fire &amp; Rescue Service.</p></div>
<ol>{"".join(f"<li>{e(x)}</li>" for x in FIRE)}</ol></div></section>

<section class="block"><div class="wrap"><div class="cta"><div><h2>Are you a registered sweep or stove fitter?</h2><p>Tell us your register and the towns you cover, and we'll check your entry and add you.</p></div><a class="btn" href="list-your-business.html">List your business</a></div></div></section>"""
emit("index.html", "Registered Chimney Sweeps by County, Checked by Hand | Sweep & Stove",
     f"{len(S)} chimney sweeps on the HETAS, NACS and APICS registers, each checked by hand and dated, plus chimney fire figures for every fire service in England.",
     home, [{"@context": "https://schema.org", "@type": "WebSite", "name": "Sweep & Stove", "url": BASE + "/"}])

# ---------- county pages ----------
def council_block(c, codes):
    """Census 2021 heating by council: homes off the gas grid (oil, wood or coal only), where stoves and open fires are commonest."""
    rows = [HEAT_BY[k] for k in codes if k in HEAT_BY]
    if len(rows) < 2:
        return ""
    sol = lambda r: float(r["wood"]) + float(r["solid"])
    off = lambda r: sol(r) + float(r["oil"])
    rows.sort(key=lambda r: -off(r))
    top = rows[0]
    body = "".join(f'<tr><th scope="row">{e(r["name"])}</th><td class="num">{int(r["households21"]):,}</td><td class="num">{off(r):.1f}%</td>'
                   f'<td class="num">{float(r["oil"]):.1f}%</td><td class="num">{sol(r):.1f}%</td><td class="num">{float(r["none"]):.1f}%</td></tr>' for r in rows)
    return (f'<section class="block"><div class="sec-head"><h2>Homes off the gas grid in {e(c)}, by council</h2>'
            f'<p>Homes heated only by oil, wood or coal are off the gas grid. Wood and coal leave the most soot, so homes burning them need sweeping most often. '
            f'{e(top["name"])} has the highest share in {e(c)}: {off(top):.1f}% of homes, against {ENG_OIL + ENG_SOLID:.1f}% across England.</p></div>'
            f'<div class="table-wrap"><table><thead><tr><th scope="col">Council area</th><th scope="col">Households</th><th scope="col">Oil, wood or coal only</th>'
            f'<th scope="col">Oil only</th><th scope="col">Wood or coal only</th><th scope="col">No central heating</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div><p class="src">{CENSUS_SRC}, households by type of central heating, 2021.</p></section>')


def which(G, c):
    """'Which sweep for which job?', from what each sweep lists on its register entry."""
    lk = lambda xs: ", ".join(f'<a href="sweeps/{x["slug"]}.html">{e(x["name"])}</a>' for x in xs)
    JOBS = [("You've just moved in, or don't know the flue's history", ("cctv", "camera"), "A camera inspection shows cracks, blockages and missing liners that a brush can't."),
            ("Birds have nested in the chimney", ("nest",), "Nesting birds are protected by law while the nest is in use, so ring early and ask when it can come out."),
            ("Rain, birds or downdraughts are getting in", ("cowl", "guard", "cage", "caps", "pots"), "A cowl or guard usually sorts it, and it can go on during the same visit."),
            ("Your stove is smoking or the glass goes black", ("smoke test", "smoke testing", "draught", "smoke evacuation", "flue integrity"), "A smoke or draught test shows whether the problem is the flue or the way the stove is being burned."),
            ("The stove itself needs attention", ("stove servic", "stove maint", "servicing and maint", "service and maint", "stove repair", "multi-fuel stove servicing"), "Ask for a service and a sweep together. APICS advises servicing at least once a year."),
            ("You want a stove or liner fitted", ("install", "lining", "liner"), "Check the installer is on a competent person scheme such as HETAS, or tell building control first.")]
    li = ""
    for q_, keys, why in JOBS:
        xs = [x for x in G if offers(x, keys)]
        li += f"<li><b>{e(q_)}.</b> {e(why)} " + (f"Listed by {lk(xs)}." if xs else "None of these sweeps lists it, so ask when you ring.") + "</li>"
    most = sorted(G, key=lambda x: -sum(offers(x, k) for _, k in SERV)); top = [x for x in most if sum(offers(x, k) for _, k in SERV) == sum(offers(most[0], k) for _, k in SERV)]
    n = sum(offers(top[0], k) for _, k in SERV)
    lead = f"If you want one visit to cover the most, {lk(top)} {'lists' if len(top) == 1 else 'each list'} {n} of the six extra services below." if n > 1 else "For a straightforward sweep, any of them will do: pick whoever covers your town and can come soonest."
    return (f'<section class="block" id="which"><div class="sec-head"><h2>Which sweep in {e(c)} should you choose?</h2><p>{lead}</p></div><ul class="which">{li}</ul>'
            '<p>Whoever you choose, <a href="guides/which-chimney-sweep.html">these are the checks to make before you book</a>.</p></section>')
def county_page(c):
    G = COUNTIES[c]; path = HUB[c]
    regs = sorted({REGS[x["register"]]["short"] for x in G})
    f = fires_for(c); codes = county_codes(c)
    towns = {}
    for x in G:
        for t in towns_of(x): towns.setdefault(t, []).append(x)
    facts = []
    if f:
        ch = pct(f["2019/20"], f["2025/26"])
        facts.append(f'<div><p class="k">Chimney fires attended by {e(" and ".join(frs_name(z) for z in COUNTY_FRS[c]))}, 2025/26</p><p class="v">{f["2025/26"]:,}</p><p class="s">{"Down" if ch < 0 else "Up"} {abs(ch):.0f}% on 2019/20 ({f["2019/20"]:,}).</p></div>')
    if codes:
        hh, sol = heat_share(codes, ["wood", "solid"]); _, none = heat_share(codes, ["none"]); _, oil = heat_share(codes, ["oil"])
        facts.append(f'<div><p class="k">Homes whose only central heating is wood or solid fuel</p><p class="v">{sol:.1f}%</p><p class="s">England: {ENG_SOLID:.1f}%. {CENSUS_SRC}, {hh:,} households.</p></div>')
        facts.append(f'<div><p class="k">Homes heated only by oil, often with a stove or open fire alongside</p><p class="v">{oil:.1f}%</p><p class="s">England: {ENG_OIL:.1f}%. No central heating at all: {none:.1f}% (England {ENG_NONE:.1f}%).</p></div>')
    fires_block = ""
    if f:
        frsn = " and ".join(frs_name(z) for z in COUNTY_FRS[c])
        shared = " The service covers more than one county, so the figures are for its whole area." if COUNTY_FRS[c][0] in ("Devon and Somerset", "Dorset and Wiltshire", "Hampshire and Isle of Wight") else ""
        fires_block = (f'<section class="block"><div class="two"><div class="flow"><h2>Chimney fires in {e(c)}</h2>'
                       f'<p>{e(frsn)} attended {f["2025/26"]:,} chimney fires in 2025/26, against {f["2019/20"]:,} in 2019/20.{shared}</p>'
                       f'<p>Across England, most chimney fires happen between October and March. If you burn wood most days, the fire service advice is to sweep quarterly while the stove is in use.</p>'
                       f'<p><a href="chimney-fires-england.html">Compare every fire and rescue service</a></p></div>'
                       f'<figure class="chart"><figcaption>Chimney fires attended, {e(frsn)}</figcaption>{bars(f)}{FIRE_SRC}</figure></div></section>')
    town_list = "".join(f'<li><b>{e(t)}</b>: ' + ", ".join(f'<a href="sweeps/{x["slug"]}.html">{e(x["name"])}</a>' for x in xs) + '</li>' for t, xs in sorted(towns.items()))
    body = (f'<div class="wrap"><div class="page-head"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">{e(c)}</li></ol></nav>'
            f'<h1>Registered chimney sweeps in {e(c)}</h1>'
            f'<p class="lede" style="margin-top:.9rem">{len(G)} sweeps on the {" and ".join(regs)} register{"s" if len(regs) > 1 else ""} say they cover {e(c)}. We read each register entry ourselves and date every check, so you can see who is trained and accountable before you book.</p>'
            + (f'<div class="facts">{"".join(facts)}</div>' if facts else "") + '</div>'
            f'<section class="block"><div class="sec-head"><h2>Compare the {len(G)} sweeps</h2><p>Services as each sweep lists them. Every sweep should give you a certificate on the day; ask about insurance whoever you book.</p></div>{matrix(G)}</section>'
            f'{which(G, c)}<section class="block"><div class="sec-head"><h2>Each sweep in detail</h2></div><div class="cards">{"".join(card(x) for x in G)}</div></section>'
            f'{fires_block}{council_block(c, codes)}'
            f'<section class="block" id="towns"><div class="sec-head"><h2>Towns these sweeps cover</h2><p>Taken from each sweep\'s register entry or its own words. If your town isn\'t listed, a sweep nearby may still come to you: ask.</p></div><ul class="towns-list">{town_list}</ul></section>'
            '<aside class="aside"><h2>Can\'t see a sweep near you?</h2><p>Search the registers directly: ' + ", ".join(f'<a href="{e(r["url"])}" rel="noopener">{e(r["name"])}</a>' for r in REG) + '. Whoever you choose, check they\'re insured and ask for a certificate on the day.</p></aside><div style="height:3rem"></div></div>')
    ld = [{"@context": "https://schema.org", "@type": "ItemList", "name": f"Registered chimney sweeps in {c}",
           "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["name"], "url": f"{BASE}/sweeps/{x['slug']}.html"} for i, x in enumerate(G)]},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": c, "item": f"{BASE}/{path}"}]}]
    emit(path, f"Chimney Sweeps in {c}: {len(G)} Registered Sweeps Compared | Sweep & Stove",
         f"Compare {len(G)} registered chimney sweeps covering {c}: register, CCTV, nest removal and stove servicing, plus local chimney fire figures from the fire service.", body, ld)
for c in HUB: county_page(c)

# ---------- one page per sweep (indexed only once the sweep has confirmed its details) ----------
for x in S:
    r = REGS[x["register"]]; c = x["county"]; hub = hub_of(c)
    peers = [q for q in COUNTIES[c] if q["slug"] != x["slug"]]
    have = [n for n, k in SERV if offers(x, k)]
    f = fires_for(c)
    conf = x.get("confirmed")
    body = (f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="../{hub or "index.html#all"}">{e(c)}</a></li><li aria-current="page">{e(x["name"])}</li></ol></nav>'
            f'<span class="reg">{REG_ICON}{e(r["short"])} register</span><h1 style="margin-top:.7rem">{e(x["name"])}</h1><p class="lede" style="margin-top:.8rem">Covers {e(x["covers"])}.</p>'
            f'<h2>Services listed</h2><ul>' + "".join(f"<li>{e(v)}</li>" for v in x["services"]) + '</ul>'
            f'<p class="note">From its <a href="{e(x["source"])}" rel="noopener">{e(r["short"])} register entry</a>, checked {e(x.get("checked", CHECKED))}' + (f', and confirmed by the business on {e(conf)}' if conf else '') + '.</p>'
            + (f'<h2>How it compares in {e(c)}</h2><p>{e(x["name"])} lists {len(have)} of the {len(SERV)} services we compare ({e(", ".join(have)) if have else "none of them by name"}). '
               + (f'{len(peers)} other registered sweep{"s" if len(peers) != 1 else ""} we\'ve checked also cover{"" if len(peers) != 1 else "s"} {e(c)}' + (f': <a href="../{hub}">compare them side by side</a>.' if hub else '.') if peers else '') + '</p>')
            + (f'<p>{e(" and ".join(frs_name(z) for z in COUNTY_FRS[c]))} attended {f["2025/26"]:,} chimney fires in 2025/26. <a href="../chimney-fires-england.html">See the figures</a>.</p>' if f else '')
            + (f'<p><a class="btn" href="https://{e(x["website"].removeprefix("https://").removeprefix("http://").rstrip("/"))}/" rel="noopener">Visit {e(x["name"])}\'s website</a></p>' if x.get("website") and " " not in x["website"] and "." in x["website"] else "")
            + '<p class="note" style="margin-top:1.5rem">Before you book any sweep: check the register entry, ask about insurance, and ask for a certificate on the day. <a href="../guides/chimney-sweep-registers-explained.html">How the registers work</a>.</p></div>')
    emit(f"sweeps/{x['slug']}.html", f"{x['name']}: {r['short']} Registered Chimney Sweep, {c} | Sweep & Stove",
         f"{x['name']} is on the {r['short']} register and covers {x['covers']}. Services it lists, and how it compares with other sweeps in {c}.",
         body, index=bool(conf))

# ---------- sweep date calculator ----------
def _rad(n, q_, xs): return f'<fieldset><legend>{q_}</legend>' + "".join(f'<label><input type="radio" name="{n}" value="{v}"><span>{t}</span></label>' for v, t in xs) + '</fieldset>'
_JS = """<script>(function(){var f=document.getElementById('sd'),o=document.getElementById('sr');if(!f)return;f.reset();var M=f.querySelector('#lm'),now=new Date();M.max=now.toISOString().slice(0,7);
var L={w:'wood',c:'house coal',s:'smokeless fuel',o:'oil',g:'gas'};function v(n){var x=f.querySelector('input[name='+n+']:checked');return x?x.value:''}
function add(d,n){return new Date(d.getFullYear(),d.getMonth()+n,1)}function mon(d){return d.toLocaleDateString('en-GB',{month:'long',year:'numeric'})}function p(t,c){var e=document.createElement('p');e.textContent=t;if(c)e.className=c;return e}
function run(){var u=v('u'),d=v('d'),k=f.querySelector('#never').checked;if(!u||!d||(!M.value&&!k))return;var n=u==='w'?(d==='y'?3:6):u==='c'?6:12,r=[],due=null;
if(k){r.push(p('Now, before you light it','big'));r.push(p('If you don\\u2019t know when it was last swept, treat it as overdue. Ask for a camera inspection too if you\\u2019ve just moved in.'));due=new Date()}
else{var a=M.value.split('-'),last=new Date(+a[0],a[1]-1,1);due=add(last,n);var m=due.getMonth(),late=due<new Date(now.getFullYear(),now.getMonth(),1);
r.push(p(late?'Overdue since '+mon(due):'Due '+mon(due),'big'));if(!late&&m>=3&&m<=7)r.push(p('That falls outside the heating season. You can leave it until just before you light the first fire, usually September, and sweeps are easier to book in summer.'));if(late)r.push(p('Have it swept before you use it again.'))}
r.push(p('For '+L[u]+(u==='w'?(d==='y'?' burned most days':' burned now and then'):'')+', that means a sweep '+({3:'every three months while it is in use',6:'twice a year',12:'once a year'})[n]+'.'));if(u==='g')r.push(p('Some gas flues are not designed to be swept. Ask a Gas Safe engineer at the yearly service.'));
if(due){if(due<now)due=new Date(now.getFullYear(),now.getMonth(),now.getDate()+7);var b=new Date(due.getFullYear(),due.getMonth(),Math.max(1,due.getDate())),z=function(x){return x.getFullYear()+('0'+(x.getMonth()+1)).slice(-2)+('0'+x.getDate()).slice(-2)},e=new Date(b);e.setDate(e.getDate()+1);
var t=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Sweep and Stove//EN','BEGIN:VEVENT','UID:'+Date.now()+'@sweepandstove.co.uk','DTSTAMP:'+z(now)+'T000000Z','DTSTART;VALUE=DATE:'+z(b),'DTEND;VALUE=DATE:'+z(e),'SUMMARY:Chimney sweep due','DESCRIPTION:Find a registered sweep at https://www.sweepandstove.co.uk/','BEGIN:VALARM','TRIGGER:-P28D','ACTION:DISPLAY','DESCRIPTION:Book your chimney sweep','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\\r\\n');
var l=document.createElement('a');l.className='btn';l.download='chimney-sweep-due.ics';l.href=URL.createObjectURL(new Blob([t],{type:'text/calendar'}));l.textContent='Add a reminder to my calendar';r.push(l)}
o.textContent='';r.forEach(function(x){o.appendChild(x)})}f.addEventListener('input',run);f.addEventListener('change',run)})();</script>"""
body = ('<div class="wrap"><div class="page-head"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">Sweep date calculator</li></ol></nav>'
        '<h1>When is your chimney sweep due?</h1><p class="lede" style="margin-top:.9rem">Tell us what you burn and when it was last swept. You\'ll get the month it\'s due and a reminder for your calendar. Nothing you enter leaves your device.</p></div>'
        '<div class="sdw"><form id="sd" onsubmit="return false">' + _rad("u", "What do you burn?", [("w", "Wood"), ("c", "House coal"), ("s", "Smokeless fuel"), ("o", "Oil"), ("g", "Gas")])
        + _rad("d", "How often do you light it in winter?", [("y", "Most days"), ("n", "Now and then")])
        + '<label class="q" for="lm">When was it last swept?</label><input type="month" id="lm" placeholder="YYYY-MM" pattern="[0-9]{4}-[0-9]{2}"><label class="nv"><input type="checkbox" id="never"> Never, or I don\'t know</label></form><div id="sr" aria-live="polite"><p>Answer the three questions and the month appears here.</p></div></div>'
        f'<section class="block"><div class="two"><div class="flow"><h2>Where the dates come from</h2><p>The fire service in West Sussex and APICS, the sweeps\' association, both say wood should be swept quarterly while in use. HETAS says at least twice a year. So we use three months if you light it most days and six if you don\'t. Coal is twice a year, and smokeless fuel, oil and gas are once a year.</p><p><a href="guides/how-often-should-you-sweep-your-chimney.html">What each organisation advises, compared</a></p></div>{chart()}</div></section>'
        '<section class="block"><div class="sec-head"><h2>Signs it needs doing sooner</h2></div><ul class="which"><li><b>Smoke comes back into the room</b> when you open the stove door.</li><li><b>The fire is slow to light</b> or won\'t draw when it used to.</li><li><b>You can smell soot</b> in the room, most of all after rain.</li><li><b>You\'ve burned damp wood.</b> It leaves tar in the flue, which is what catches light in a chimney fire.</li><li><b>Bits of twig or soot fall into the grate.</b> It may be a nest.</li></ul><p>Never light a fire if your carbon monoxide alarm has gone off. Open the windows, leave the house and get help.</p></section>'
        f'<section class="block"><div class="sec-head"><h2>Find a registered sweep</h2></div><ul class="counties">{"".join(county_li(c) for c in order if hub_of(c))}</ul></section></div>' + _JS)
emit("when-is-my-chimney-sweep-due.html", "When Is My Chimney Sweep Due? Free Date Calculator | Sweep & Stove",
     "Work out when your chimney needs sweeping next, by fuel, how often you light it and when it was last swept, then add a reminder to your calendar.", body)

# ---------- chimney fires data page ----------
rows = []
for name, rr in sorted(FIRES.items()):
    a, b = int(rr["2019/20"]), int(rr["2025/26"])
    ch = pct(a, b) if a >= 10 else None
    rows.append(f'<tr><th scope="row">{e(frs_name(name))}</th>' + "".join(f'<td class="n">{int(rr[y]):,}</td>' for y in YEARS)
                + (f'<td class="n {"down" if ch < 0 else "up"}">{ch:+.0f}%</td>' if ch is not None else '<td class="n">&ndash;</td>') + '</tr>')
tot_row = '<tr><th scope="row">England</th>' + "".join(f'<td class="n"><b>{eng[y]:,}</b></td>' for y in YEARS) + f'<td class="n down"><b>{pct(eng["2019/20"], eng["2025/26"]):+.0f}%</b></td></tr>'
top = sorted(FIRES.items(), key=lambda kv: -int(kv[1]["2025/26"]))[:5]
qs = {"Apr to Jun": q["Apr-Jun"], "Jul to Sep": q["Jul-Sep"], "Oct to Dec": q["Oct-Dec"], "Jan to Mar": q["Jan-Mar"]}
body = (f'<div class="wrap"><div class="page-head"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">Chimney fires by fire service</li></ol></nav>'
        f'<h1>Chimney fires in England, by fire and rescue service</h1>'
        f'<p class="lede" style="margin-top:.9rem">Fire and rescue services in England attended {eng["2025/26"]:,} chimney fires in 2025/26, {abs(pct(eng["2019/20"], eng["2025/26"])):.0f}% fewer than the {eng["2019/20"]:,} of 2019/20. Here is every service\'s count for the last seven years, from the government\'s own incident statistics.</p></div>'
        f'<section class="block"><div class="two"><figure class="chart"><figcaption>Chimney fires attended in England, by year</figcaption>{bars(eng)}{FIRE_SRC}</figure>'
        f'<figure class="chart"><figcaption>When chimney fires happen: England, 2023/24 to 2025/26 combined</figcaption>{bars(qs, hi_last=False)}<p class="src">{winter:.0f}% fell between October and March. Same source.</p></figure></div></section>'
        f'<section class="block"><div class="sec-head"><h2>Every fire and rescue service</h2><p>The services with the most chimney fires in 2025/26 were {", ".join(f"{frs_name(n)} ({int(v["2025/26"]):,})" for n, v in top[:3])}. Rural services with many homes heated by wood or coal see the most. The change column is shown where a service had at least 10 in 2019/20.</p></div>'
        f'<div class="table-wrap"><table><thead><tr><th scope="col">Fire and rescue service</th>' + "".join(f'<th scope="col" class="n">{y}</th>' for y in YEARS) + '<th scope="col" class="n">Change since 2019/20</th></tr></thead><tbody>'
        + "".join(rows) + tot_row + '</tbody></table></div>'
        f'<p class="note" style="margin-top:.8rem">Source: <a href="{e(FIRE_META["url"])}" rel="noopener">MHCLG fire statistics data tables, FIRE0102</a> (raw data tab, incident type "Chimney Fires"), published {e(FIRE_META["published"])}; next update due {e(FIRE_META["next_update"])}. Counts are for financial years, April to March. Summed and checked by Sweep &amp; Stove on {e(FIRE_META["checked"])}. You\'re welcome to use these figures; please link to this page.</p></section>'
        '<section class="block"><div class="two"><div class="flow"><h2>What the figures mean for you</h2><p>Chimney fires start when soot and tar in the flue catch light. A sweep removes them, which is why the fire service advises sweeping at least once a year, and quarterly for wood while the stove is in daily use.</p><p><a href="guides/how-often-should-you-sweep-your-chimney.html">How often to sweep, by fuel</a> and <a href="guides/chimney-fire-what-to-do.html">what to do if your chimney catches fire</a>.</p></div>'
        f'<div class="flow"><h2>Find a registered sweep</h2><ul>{"".join(f"<li><a href=\"{v}\">{e(c)}</a></li>" for c, v in sorted(HUB.items()))}</ul></div></div></section><div style="height:2rem"></div></div>')
ld = [{"@context": "https://schema.org", "@type": "Dataset", "name": "Chimney fires attended by fire and rescue services in England, 2019/20 to 2025/26",
       "description": "Annual counts of chimney fires attended by each fire and rescue service in England, summed from the MHCLG FIRE0102 incident statistics.",
       "url": f"{BASE}/chimney-fires-england.html", "creator": {"@type": "Organization", "name": "Sweep & Stove"},
       "isBasedOn": FIRE_META["url"], "temporalCoverage": "2019-04-01/2026-03-31", "spatialCoverage": "England", "license": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/"}]
emit("chimney-fires-england.html", "Chimney Fires in England by Fire and Rescue Service, 2019 to 2026 | Sweep & Stove",
     f"Chimney fires attended by every fire and rescue service in England from 2019/20 to 2025/26: {eng['2025/26']:,} last year, down {abs(pct(eng['2019/20'], eng['2025/26'])):.0f}% since 2019/20.", body, ld)

# ---------- guides ----------
def guide(path, title, desc, h1, crumb, body):
    emit(path, title, desc, f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">{e(crumb)}</li></ol></nav><h1>{e(h1)}</h1>{body}<p class="note" style="margin-top:2rem">Checked 22 December 2026.</p></div>')
QA1 = [("How often should a wood burner be swept?", "West Sussex Fire & Rescue Service advises quarterly while it's in use. HETAS advises at least twice a year."),
       ("How often should a coal fire be swept?", "Twice a year for bituminous house coal, and once a year for smokeless fuel."),
       ("When is the best time to sweep?", "HETAS suggests just before the heating season starts and after a long period without use."),
       ("Can I clean my chimney with a vacuum cleaner?", "No. The fire service says a vacuum cleaner is not enough to clean a chimney.")]
guide("guides/how-often-should-you-sweep-your-chimney.html", "How Often Should You Sweep Your Chimney? By Fuel | Sweep & Stove",
      "How often to sweep a chimney for wood, coal, smokeless fuel, oil and gas, from the fire service and HETAS, and the best time of year to do it.",
      "How often should you sweep your chimney?", "How often",
      '<!--photo:woodburner:wide--><p class="lede">It depends on what you burn. Wood and house coal leave the most soot and tar, so they need sweeping most often.</p><div style="margin-top:1.4rem">' + chart() + '</div>' +
      '<h2>Which advice should you follow?</h2><p>Fire services and trade bodies don\'t quite agree. Here is what each one says. If yours is a wood burner you light most days in winter, go with the strictest.</p>'
      '<div class="table-wrap"><table><thead><tr><th scope="col">Fuel</th><th scope="col">West Sussex Fire &amp; Rescue</th><th scope="col">Dorset &amp; Wiltshire Fire and Rescue</th><th scope="col">APICS</th></tr></thead><tbody>'
      '<tr><th scope="row">Wood</th><td>Quarterly while in use</td><td>Twice a year</td><td>Quarterly while in use</td></tr>'
      '<tr><th scope="row">House coal</th><td>Twice a year</td><td>At least once a year</td><td>Twice a year</td></tr>'
      '<tr><th scope="row">Smokeless fuel</th><td>Once a year</td><td>At least once a year</td><td>Once a year</td></tr>'
      '<tr><th scope="row">Oil</th><td>Once a year</td><td>Once a year</td><td>Once a year</td></tr>'
      '<tr><th scope="row">Gas</th><td>Once a year, if the flue is made for sweeping</td><td>Once a year</td><td>Once a year, if the flue is made for sweeping</td></tr></tbody></table></div>'
      '<p class="note">Sources: <a href="https://www.dwfire.org.uk/safety/safety-at-home/chimney-safety/" rel="noopener">Dorset &amp; Wiltshire FRS</a> and <a href="https://www.apics.org.uk/faqs/" rel="noopener">APICS, quoting the Solid Fuel Association</a>, read on 22 December 2026.</p>'
      + "".join(f"<h2>{e(qq)}</h2><p>{e(a)}</p>" for qq, a in QA1) +
      '<h2>Does a lined chimney need sweeping?</h2><p>Yes. APICS says a liner doesn\'t change that: at least once a year, and every three months while in use if your sweep advises it.</p>'
      '<h2>How do you know it needs doing sooner?</h2><p>Three signs. Smoke comes back into the room, the fire is slow to draw, or soot drops into the hearth. Blackened stove glass usually means the wood isn\'t burning hot enough, which also puts more tar up the flue, according to the sweeps\' campaign <a href="https://burnright.co.uk/" rel="noopener">Burnright</a>.</p>'
      '<h2>What to do with the ash</h2><p>Dorset &amp; Wiltshire Fire and Rescue warns that ash can stay hot for several days. Put it in a metal container with a tight lid, keep that outdoors and away from decking or sheds, and never tip it into a bag or cardboard box.</p>'
      '<h2>Can you test the stove door yourself?</h2><p>Yes. With the stove cold, shut the door on a strip of newspaper and pull. If it slides out, the rope seal needs adjusting or replacing. Try it in a few places round the door.</p>' +
      f'<h2>Why it matters</h2><p>Soot and tar build up in the flue. A regular sweep helps prevent chimney fires, carbon monoxide poisoning and damage to the chimney itself. Fire services in England attended {eng["2025/26"]:,} chimney fires in 2025/26 (<a href="../chimney-fires-england.html">see the figures</a>). Fit a carbon monoxide alarm in any room with a fire or stove.</p>')
guide("guides/chimney-sweep-registers-explained.html", "Chimney Sweep Registers Explained: HETAS, NACS, APICS | Sweep & Stove",
      "What the HETAS, NACS and APICS chimney sweep registers mean, what members must do, and how to check a sweep yourself.",
      "Chimney sweep registers, explained", "Registers",
      '<p class="lede">A register is the quickest way to know a sweep has been trained and is accountable to someone. These are the ones we check against.</p>' + "".join(
          f'<h2>{e(r["name"])}</h2><p>{e(r["long"])}</p><p><a href="{e(r["url"])}" rel="noopener">Search {e(r["short"])}</a>. Sweeps on it that we\'ve checked: {regs_count.get(r["id"], 0)}.</p>' for r in REG) +
      '<h2>Which register should you look for?</h2><p>For a sweep, any of them. Each one trains or assesses its members and holds them to a standard. For fitting a stove, look for HETAS: it describes itself as the only competent person scheme that specialises in solid fuel and biomass, which means a registered installer can certify the work.</p>'
      '<div class="table-wrap"><table><thead><tr><th scope="col">Register</th><th scope="col">What it says it checks</th><th scope="col">Best for</th></tr></thead><tbody>'
      '<tr><th scope="row">HETAS</th><td>Approved sweeps are trained, and you get paperwork afterwards</td><td>Sweeping and stove fitting from one register</td></tr>'
      '<tr><th scope="row">NACS</th><td>Assessed as competent, insured, and must issue a certificate for every chimney</td><td>A certificate every time</td></tr>'
      '<tr><th scope="row">APICS</th><td>Members pass an assessment before joining and follow a code of conduct</td><td>Independent local sweeps with a public profile</td></tr>'
      '<tr><th scope="row">Guild of Master Chimney Sweeps</th><td>A not-for-profit trade body with its own training and assessment</td><td>Another list to try if nobody else is near</td></tr></tbody></table></div>'
      '<p class="note">From each organisation\'s own website, read on 22 December 2026. We list sweeps from HETAS, NACS and APICS so far.</p>'
      '<h2>How to check a sweep in two minutes</h2><ol class="steps"><li>Search their business name on the register they say they belong to, not on their own website.</li><li>Check that the phone number matches.</li><li>Ask for the name of their insurer.</li><li>Ask whether the certificate is included in the price.</li></ol>'
      '<h2>What every registered sweep should do</h2><ul><li>Show you proof of insurance if you ask.</li><li>Give you a certificate on the day of the sweep.</li><li>Tell you when the next sweep is due.</li></ul>')
guide("guides/what-is-a-chimney-sweep-certificate.html", "What Is a Chimney Sweep Certificate? | Sweep & Stove",
      "What a chimney sweep certificate is, what it shows, and what it doesn't promise.", "What is a chimney sweep certificate?", "Certificates",
      '<p class="lede">A certificate is the record that your chimney was swept, by whom and when.</p>'
      '<figure class="cert" style="margin-top:1.4rem"><p class="cert-title">Certificate of chimney sweeping: what one records</p><dl><div><dt>Address</dt><dd>The property swept</dd></div><div><dt>Date swept</dt><dd class="hand">12 / 12</dd></div>'
      '<div><dt>Appliance and fuel</dt><dd class="hand">Wood burner, logs</dd></div><div><dt>Swept by</dt><dd>The sweep and their register</dd></div><div><dt>Next sweep due</dt><dd class="hand">March, while in use</dd></div></dl><figcaption>An illustration of the details, not a real certificate.</figcaption></figure>'
      '<h2>What it shows</h2><p>NACS members must issue a NACS Certificate of Chimney Sweeping for every chimney they clean, on the day, and advise when the next sweep is due. HETAS approved sweeps also give you documentation after the sweep.</p>'
      '<h2>What it doesn\'t promise</h2><p>NACS is clear that its certificate is not a guarantee or warranty that the fireplace, appliance or chimney is safe. It records the sweep.</p>'
      '<h2>Who might ask to see it</h2><p>Home insurers sometimes want proof that the chimney was swept, so read your policy for the words "swept" and "certificate". A buyer\'s solicitor may ask as well. If you rent, ask your landlord for the latest one before you light a fire.</p>'
      '<h2>What to check before the sweep leaves</h2><ul><li>Your address and the date are right.</li><li>It names the appliance and the fuel you burn.</li><li>Any faults are written down, not just mentioned at the door.</li><li>It says when the next sweep is due.</li><li>You can read the sweep\'s name and which register they\'re on.</li></ul>'
      '<h2>A gas certificate is something else</h2><p>If you rent a home with gas, the landlord must have a Gas Safe registered engineer check the appliances every year and give you a copy of the record. A sweep\'s certificate doesn\'t replace it.</p>'
      '<h2>Why keep it</h2><p>It\'s your proof of when the chimney was last swept. Keep it with your home paperwork, and check whether your home insurer asks for one.</p>')
guide("guides/chimney-fire-what-to-do.html", "Chimney Fire: What To Do, Step by Step | Sweep & Stove",
      "What to do if your chimney catches fire, from West Sussex Fire & Rescue Service, and how to stop it happening.", "What to do if your chimney catches fire", "Chimney fires",
      '<p class="lede">Always call the fire service, even if the fire seems to be under control. The call is free.</p><ol class="steps">' + "".join(f"<li>{e(x)}</li>" for x in FIRE) + '</ol>'
      '<h2>Preventing a chimney fire</h2><ul><li>Have the chimney swept as often as your fuel needs (<a href="how-often-should-you-sweep-your-chimney.html">see how often</a>).</li><li>Use a fireguard to catch sparks.</li><li>Put the fire out before you go to bed or leave the house.</li><li>Never block air bricks, vents or flues.</li><li>Fit a carbon monoxide alarm and a smoke alarm.</li></ul>'
      f'<h2>After a chimney fire</h2><p>Don\'t light it again until a professional has inspected it. Burnright, the sweeps\' campaign, warns that a second fire in a damaged chimney could be a disaster. Ask for a camera inspection, and keep the report for your insurer.</p><h2>How common are they?</h2><p>Fire services in England attended {eng["2025/26"]:,} chimney fires in 2025/26, most of them between October and March. <a href="../chimney-fires-england.html">Figures for every fire and rescue service</a>.</p>')
guide("guides/which-chimney-sweep.html", "Which Chimney Sweep Should You Choose? What to Check | Sweep & Stove",
      "How to choose a chimney sweep: which register to check, what to ask on the phone, what a proper sweep includes and the signs to walk away.", "Which chimney sweep should you choose?", "Choosing a sweep",
      '<p class="lede">Anyone can buy a set of brushes and call themselves a sweep. A register entry, insurance and a certificate are what separate a professional from someone with a van.</p>'
      '<h2>The four things to check</h2><ol class="steps"><li><b>A register.</b> HETAS, NACS, APICS or the Guild of Master Chimney Sweeps. Look them up on the register itself. <a href="chimney-sweep-registers-explained.html">What each register means</a>.</li>'
      '<li><b>Insurance.</b> Ask who it\'s with. NACS members must hold public liability insurance.</li><li><b>A certificate on the day.</b> <a href="what-is-a-chimney-sweep-certificate.html">What it should say</a>.</li><li><b>That they do your kind of flue.</b> An open fire, a lined stove, an Aga and a gas flue are different jobs.</li></ol>'
      '<h2>Which sweep for which job?</h2><div class="table-wrap"><table><thead><tr><th scope="col">Your situation</th><th scope="col">Ask for</th></tr></thead><tbody>'
      '<tr><th scope="row">Yearly sweep, no problems</th><td>Any registered sweep who covers your town</td></tr><tr><th scope="row">New house, or a fireplace nobody has used for years</th><td>A sweep and a camera inspection before you light anything</td></tr>'
      '<tr><th scope="row">Nest or blockage</th><td>Nest removal, then a cowl or bird guard</td></tr><tr><th scope="row">Smoke in the room</th><td>A smoke or draught test. Stop using the fire until it\'s done</td></tr>'
      '<tr><th scope="row">Stove hard to control</th><td>A stove service at the same visit</td></tr><tr><th scope="row">Fitting a stove or liner</th><td>A HETAS registered installer</td></tr></tbody></table></div>'
      '<h2>What to ask on the phone</h2><ul><li>Which register are you on, and under what name?</li><li>Is the certificate included in the price?</li><li>Do you do a smoke test after sweeping?</li><li>What do I need to move or cover before you come?</li><li>If you find a problem, will you show me it on a photo or camera?</li></ul>'
      '<h2>When to be careful</h2><ul><li>They only offer to vacuum it. Fire services say a vacuum cleaner isn\'t enough to clean a chimney.</li><li>They can\'t name a register, or the register has never heard of them.</li><li>They find an expensive fault and won\'t show you. Get a second opinion.</li></ul>'
      '<h2>When to book</h2><p>Before you light the first fire of the season, and again partway through winter if you burn wood. Most chimney fires happen between October and March. <a href="../chimney-sweeping-calendar.html">The month by month guide</a>.</p>'
      f'<h2>Find one near you</h2><ul>{"".join(f"<li><a href=\"../{v}\">Registered chimney sweeps in {e(c)}</a></li>" for c, v in sorted(HUB.items()))}</ul>'
      '<h2>In a smoke control area?</h2><p>Many towns are. There you can only burn wood in a stove approved by Defra, and in England the penalty for smoke from the chimney is up to £300. Your council can tell you if you\'re in one. <a href="https://www.gov.uk/smoke-control-area-rules" rel="noopener">The rules on GOV.UK</a>.</p>')
emit("guides/index.html", "Chimney & Stove Guides | Sweep & Stove", "Sweep & Stove's guides to chimney sweeping and stoves.",
     '<div class="wrap prose"><h1>Guides</h1><ul><li><a href="which-chimney-sweep.html">Which chimney sweep should you choose?</a></li><li><a href="how-often-should-you-sweep-your-chimney.html">How often should you sweep your chimney?</a></li><li><a href="chimney-sweep-registers-explained.html">Chimney sweep registers, explained</a></li><li><a href="what-is-a-chimney-sweep-certificate.html">What is a chimney sweep certificate?</a></li><li><a href="chimney-fire-what-to-do.html">What to do if your chimney catches fire</a></li><li><a href="../chimney-fires-england.html">Chimney fires in England, by fire and rescue service</a></li></ul></div>')

# ---------- calendar ----------
DT = json.load(open(os.path.join(ROOT, "data", "dates.json"), encoding="utf-8"))["items"]
live = sorted([x for x in DT if datetime.date.fromisoformat(x["end"]) >= TODAY], key=lambda x: x["start"])
MONTHS = [("January to February", "Peak burning. If you didn't book in autumn, book now, and book a mid-season sweep if a wood burner is in daily use."),
          ("March to May", "The heating season winds down. A good time for a spring sweep, which clears soot and tar before damp summer air turns it acidic."),
          ("June to August", "The quietest time for sweeps, so dates are easiest to get. Ideal for a sweep, a stove service or fitting a cowl or bird guard."),
          ("September", "Chimney Fire Safety Week, run by HETAS with the Fire Kills campaign, usually falls in early September. Bookings start to climb."),
          ("October to November", "Sweeps' busiest months. Book well ahead, ideally before the clocks go back, so the chimney is swept before you light the first fire."),
          ("December", "Book early in the month if you want a fire for Christmas. Many sweeps are fully booked in the last two weeks.")]
items = "".join(f'<li class="date-item"><h3>{e(x["title"])}</h3><p class="when">{e(x["when"])}</p><p>{e(x["text"])}</p><p class="src">Source: <a href="{e(x["url"])}" rel="noopener">{e(x["src"])}</a>, checked {e(x["checked"])}.</p></li>' for x in live)
body = ('<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">When to book</li></ol></nav>'
        '<h1>When to book a chimney sweep</h1><p class="lede">A month-by-month guide to the sweeping year, plus the dates and rule changes that matter if you have an open fire or a stove.</p>'
        f'<h2>The sweeping year</h2><p>Over the last three years, {winter:.0f}% of chimney fires in England happened between October and March, so the months before that matter most.</p><dl class="cal">' + "".join(f'<div><dt>{e(m)}</dt><dd>{e(t)}</dd></div>' for m, t in MONTHS) + '</dl>'
        + (f'<h2>Dates and rules to know</h2><ul class="date-list">{items}</ul>' if live else "")
        + '<h2>Can I still burn wood in my stove?</h2><p>Yes. In England the rules restrict what can be sold: small bags of firewood must be certified Ready to Burn, with 20% moisture or less. In a smoke control area you must also use an approved appliance or authorised fuel. Your district or borough council keeps the smoke control map: search its website for "smoke control area".</p>'
        '<h2>Ready to book?</h2><p><a class="btn" href="index.html#counties">Find a registered sweep</a></p>'
        f'<p>Also see <a href="guides/how-often-should-you-sweep-your-chimney.html">how often to sweep, by fuel</a> and <a href="guides/chimney-fire-what-to-do.html">what to do in a chimney fire</a>.</p><p class="note">Checked {CHECKED}.</p></div>')
emit("chimney-sweeping-calendar.html", "When to Book a Chimney Sweep: Month by Month (UK) | Sweep & Stove",
     "The best time to book a chimney sweep in the UK, month by month, plus Chimney Fire Safety Week and the Ready to Burn and smoke control rules.", body)

# ---------- about, form, legal, thanks, 404 ----------
emit("about.html", "How We Check | Sweep & Stove", "How Sweep & Stove checks chimney sweeps and where its figures come from.",
     '<div class="wrap prose"><h1>How we check</h1><p class="lede">We only list sweeps and stove fitters who appear on a recognised register, and we read each listing ourselves.</p>'
     '<h2>Where the information comes from</h2><p>The register a business is on, and what its register entry says, comes from the register itself on the date shown. Anything else, like the towns covered or services, comes from the register entry or the business. When a sweep confirms its details to us in writing, we say so and date it.</p>'
     '<h2>Figures</h2><p>Chimney fire counts come from the government\'s fire and rescue incident statistics (MHCLG, table FIRE0102). Heating figures come from Census 2021 (ONS, table TS046). Each figure names its source and year where it appears.</p>'
     '<h2>What we never do</h2><ul><li>We never publish a home address. Most sweeps work from home, so we show only the towns they cover.</li><li>We never list a business we haven\'t found on a register.</li><li>No business can pay to change what we say about it.</li></ul>'
     '<h2>Something wrong?</h2><p>Email rory@sweepandstove.co.uk and we\'ll correct it.</p></div>')
emit("list-your-business.html", "List Your Sweeping or Stove Business | Sweep & Stove",
     "Registered chimney sweeps and stove fitters anywhere in the UK can ask to be listed on Sweep & Stove.",
     '<div class="wrap prose"><h1>List your business</h1><p class="lede">If you\'re on a recognised register (HETAS, NACS, APICS or similar), you\'re welcome on Sweep &amp; Stove. Tell us your register and the towns you cover, and we\'ll check your entry and add you.</p>'
     '<form class="form" name="business-listing" method="POST" action="thanks.html" data-netlify="true" netlify-honeypot="company"><input type="hidden" name="form-name" value="business-listing">'
     '<p class="hp"><label>Leave this empty <input name="company" tabindex="-1" autocomplete="off"></label></p>'
     '<label for="b">Business name</label><input id="b" name="business" required><label for="n">Your name</label><input id="n" name="name" required autocomplete="name">'
     '<label for="em">Email</label><input id="em" name="email" type="email" required autocomplete="email"><label for="w">Website</label><input id="w" name="website" type="url" placeholder="https://">'
     '<label for="r">Register(s) you\'re on</label><input id="r" name="register"><label for="t">Towns you cover</label><input id="t" name="towns">'
     '<label for="m">Anything else</label><textarea id="m" name="message" rows="4"></textarea>'
     '<button class="btn" type="submit">Send</button><p class="fine">We use these details only to list your business. <a href="privacy.html">Privacy notice</a></p></form></div>')
import sys as _sys; _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from legal import privacy_html, terms_html, SITES as _LS
_L = dict(_LS["sweep-and-stove"])
emit("privacy.html", "Privacy Notice | Sweep & Stove", "How Sweep & Stove uses personal information, and your rights.",
     '<div class="wrap prose">' + privacy_html(**{**_L, "extra": _L.get("extra_privacy", "")}) + '</div>')
emit("terms.html", "Terms of Use | Sweep & Stove", "The terms for using Sweep & Stove.",
     '<div class="wrap prose">' + terms_html(**{**_L, "extra": _L.get("extra_terms", "")}) + '</div>')
emit("thanks.html", "Thank You | Sweep & Stove", "Thanks for getting in touch.", '<div class="wrap prose"><h1>Thank you</h1><p class="lede">We\'ve got your details and will be in touch soon.</p></div>', index=False)
emit("404.html", "Page Not Found | Sweep & Stove", "This page doesn't exist.", '<div class="wrap prose"><h1>We can\'t find that page</h1><p><a href="/">Go to the homepage</a> or <a href="/#counties">find a sweep by county</a>.</p></div>', index=False)

# ---------- redirects for retired town pages, sitemap, robots ----------
red = ["# Town pages were retired on 17 Dec 2026: towns are listed on the county page."]
town_county = {}
for x in S:
    for t in towns_of(x) + x.get("towns", []):
        if t not in COUNTY_WORDS: town_county.setdefault(t, x["county"])
for t in sorted(set(town_county) | set(ALL_TOWNS)):
    dest = "/" + (hub_of(town_county.get(t, "")) or "")
    slug = f"chimney-sweeps-{slugify(t)}"
    red += [f"/{slug}.html {dest} 301", f"/{slug} {dest} 301"]
extra = os.path.join(ROOT, "data", "retired_urls.txt")
if os.path.exists(extra):
    for line in open(extra, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and line not in red: red.append(line)
write("_redirects", "\n".join(red) + "\n")
for p in os.listdir(SITE):
    if p.startswith("chimney-sweeps-") and p.endswith(".html"): os.remove(os.path.join(SITE, p))
urls = [("" if p == "index.html" else p.replace("guides/index.html", "guides/")) for p in INDEXED if p not in ("privacy.html", "terms.html")]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{BASE}/{u}</loc><lastmod>{LAST_ISO}</lastmod></url>" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print("built:", len(S), "sweeps;", len(HUB), "county pages;", len(INDEXED), "indexed pages")
