"""Sweep & Stove: build the static site from data/sweeps.json. Safe to re-run.
Rules: only sweeps listed on a recognised register (HETAS, NACS, APICS, ...); facts only from the
register or the business itself; every listing dated; never a home address."""
import html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.path.join(ROOT, "site")
D = json.load(open(os.path.join(ROOT, "data", "sweeps.json"), encoding="utf-8"))
CHECKED = D["checked"]; S = D["sweeps"]; REG = D["registers"]
slugify = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and")).strip("-")
for x in S: x["slug"] = slugify(x["name"])
EAST = {"Brighton", "Hove", "Lewes", "Uckfield", "Ringmer", "Eastbourne", "Hastings"}
TOWNS = ["Brighton", "Worthing", "Lewes", "Uckfield", "Eastbourne", "Hastings", "Chichester", "Bognor Regis", "Littlehampton", "Arundel", "Steyning", "Pulborough"]
def covers(x, t): return t in x.get("towns", []) or ("East Sussex" in x.get("towns", []) and t in EAST)
SUSSEX_TOWNS = list(TOWNS)
COUNTY_WORDS = {"East Sussex", "West Sussex", "Sussex"}
for x in S:
    x.setdefault("county", "Sussex")
    for t in x.get("towns", []):
        if t not in TOWNS and t not in COUNTY_WORDS and x["county"] != "Sussex": TOWNS.append(t)
TOWN_COUNTY = {t: ("Sussex" if t in SUSSEX_TOWNS else next(x["county"] for x in S if t in x.get("towns", []))) for t in TOWNS}
COUNTIES = {}
for x in S: COUNTIES.setdefault(x["county"], []).append(x)
COUNTY_PAGE = {c: ("registered-chimney-sweeps-sussex.html" if c == "Sussex" else f"registered-chimney-sweeps-{slugify(c)}.html") for c in COUNTIES if c == "Sussex" or len(COUNTIES[c]) >= 3}
COUNTY_LINKS = ", ".join(f'<a href="{v}">{html.escape(c)}</a>' for c, v in COUNTY_PAGE.items())
def cpage(t): return COUNTY_PAGE.get(TOWN_COUNTY.get(t, "Sussex"), "index.html")
def cname(t): c = TOWN_COUNTY.get(t, "Sussex"); return c if c in COUNTY_PAGE else "UK"
TOWN_PAGE = {t: f"chimney-sweeps-{slugify(t)}.html" for t in TOWNS}
UNS = {"stove": ("1605357625516-575fec3e086b", "Matt Seymour", "A black wood burner against a brick wall"),
       "fire": ("1473188265206-1c23fe95d039", "Alvaro Serrano", "A fire burning in a fireplace"),
       "hearth": ("1641910600937-5ea798de9fe6", "Nikolay Smeh", "A chair beside a lit fireplace")}
def uimg(k, w=1400, h=None, lazy=True, sizes="100vw", cls=""):
    pid, who, what = UNS[k]
    u = lambda W: f"https://images.unsplash.com/photo-{pid}?auto=format&amp;fit=crop&amp;w={W}" + (f"&amp;h={int(W*h/w)}" if h else "") + "&amp;q=70"
    return (f'<img{cls} src="{u(w)}" srcset="{u(700)} 700w, {u(w)} {w}w, {u(2000)} 2000w" sizes="{sizes}" alt="{e(what)}" width="{w}" height="{h or int(w*.6)}"'
            + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '>')
BASE = "https://www.sweepandstove.co.uk"
e = lambda s: html.escape(str(s), quote=True)

NAV = [("registered-chimney-sweeps-sussex.html", "Find a sweep"), ("guides/how-often-should-you-sweep-your-chimney.html", "How often"),
       ("guides/chimney-sweep-registers-explained.html", "Registers"), ("guides/chimney-fire-what-to-do.html", "Chimney fires"),
       ("chimney-sweeping-calendar.html", "When to book"), ("list-your-business.html", "For sweeps")]

# Christmas dressing: set XMAS = False in January and rebuild to take it all down.
XMAS = True
def page(path, title, desc, body, ld=None):
    up = "../" * path.count("/")
    XC = ' class="xmas"' if XMAS else ""
    nav = "".join(f'<li><a href="{up}{h}"{" aria-current=\"page\"" if h == path else ""}>{t}</a></li>' for h, t in NAV)
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    canon = BASE + "/" + ("" if path == "index.html" else path.replace("guides/index.html", "guides/"))
    return f"""<!doctype html>
<html lang="en-GB"{XC}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Sweep &amp; Stove">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:locale" content="en_GB"><meta name="theme-color" content="#1F1714">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{up}assets/fonts/archivo-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css">
{lds}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="head"><div class="wrap head-in">
<a class="logo" href="{up or './'}"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M11 3h10v8l5 4v14H6V15l5-4z"/><path class="ember" d="M16 18c3 2.6 3.6 5.4 1.6 7.4-1 1-2.6 1.1-3.6.2-1.3-1.2-1-3 .3-4.2.2 1 .9 1.6 1.6 1.4.9-.3 1-2.4.1-4.8z"/></svg>Sweep <span>&amp;</span> Stove</a>
<nav aria-label="Main"><ul>{nav}</ul></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap foot-in">
<div><a class="logo" href="{up or './'}">Sweep <span>&amp;</span> Stove</a><p>An independent guide to registered chimney sweeps and stove fitters. We list only businesses on a recognised register, and date every check.</p></div>
<div><h2>Find</h2><ul><li><a href="{up}registered-chimney-sweeps-sussex.html">Registered chimney sweeps in Sussex</a></li><li><a href="{up}chimney-sweeps-brighton.html">Brighton</a></li><li><a href="{up}chimney-sweeps-worthing.html">Worthing</a></li><li><a href="{up}chimney-sweeps-chichester.html">Chichester</a></li><li><a href="{up}chimney-sweeps-lewes.html">Lewes</a></li><li><a href="{up}list-your-business.html">List your business, free</a></li></ul></div>
<div><h2>Guides</h2><ul><li><a href="{up}guides/how-often-should-you-sweep-your-chimney.html">How often to sweep</a></li><li><a href="{up}guides/chimney-sweep-registers-explained.html">Sweep registers explained</a></li><li><a href="{up}guides/what-is-a-chimney-sweep-certificate.html">Sweep certificates</a></li><li><a href="{up}guides/chimney-fire-what-to-do.html">What to do in a chimney fire</a></li><li><a href="{up}chimney-sweeping-calendar.html">When to book a sweep</a></li></ul></div>
<div><h2>Sweep &amp; Stove</h2><ul><li><a href="{up}about.html">How we check</a></li><li><a href="{up}privacy.html">Privacy notice</a></li></ul></div>
</div><div class="wrap foot-base"><span>© 2026 Sweep &amp; Stove</span><span>Registers checked {CHECKED}</span></div></footer>
</body>
</html>
"""
def write(path, s):
    full = os.path.join(SITE, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(s)
def faq_ld(qa): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}

# How often: West Sussex Fire & Rescue Service advice (times a year; wood = quarterly when in use)
FREQ = [("Wood", 4, "Quarterly while in use"), ("Bituminous coal", 2, "Twice a year"), ("Smokeless fuel", 1, "Once a year"),
        ("Oil", 1, "Once a year"), ("Gas", 1, "Once a year, if the flue is designed for sweeping")]
def chart(compact=False):
    rows = "".join(f'<li><span class="f-name">{e(n)}</span><span class="f-bar" style="--n:{t}" aria-hidden="true">{"<i></i>" * t}</span><span class="f-text">{e(x)}</span></li>' for n, t, x in FREQ)
    return (f'<figure class="freq"><figcaption>How often to have your chimney swept, by fuel</figcaption><ol class="freq-list">{rows}</ol>'
            '<p class="freq-src">Advice from West Sussex Fire &amp; Rescue Service. HETAS advises at least twice a year for wood or house coal and at least once a year for smokeless fuel, ideally just before the heating season and after a long time unused.</p></figure>')

FIRE = ["Get everyone out of the room and shut the door.", "Call 999 and ask for the fire service, even if the fire seems to be under control.",
        "If it's safe and you have time, shut down a stove's air vents as far as they go.", "Move furniture and rugs away from the fireplace.",
        "Feel the chimney breast in other rooms for heat, and keep the way to the loft clear for firefighters."]
CHECKS = [("On a register", "Choose a sweep listed by a recognised scheme such as HETAS, NACS or APICS. Each one sets standards for its members."),
          ("Insured", "NACS members must hold public liability insurance. Whoever you book, ask to see it."),
          ("A certificate on the day", "A registered sweep gives you a certificate when the job is done, with advice on when the next sweep is due.")]

# ---------- home ----------
def srow(x, up=""):
    r = next(q for q in REG if q["id"] == x["register"])
    return (f'<li class="sw-row"><a class="sw-name" href="{up}sweeps/{x["slug"]}.html">{e(x["name"])}</a>'
            f'<span class="sw-area">{e(x["covers"])}</span><span class="badge">{e(r["short"])}</span>'
            f'<a class="sw-check" href="{e(x["source"])}" rel="noopener">See register entry</a></li>')
reg_rows = "".join(f'<tr><th scope="row">{e(r["short"])}</th><td>{e(r["what"])}</td><td><a href="{e(r["url"])}" rel="noopener">{e(r["url"].split("//")[1].rstrip("/"))}</a></td></tr>' for r in REG)
import random as _r
_rr = _r.Random(5)
EMBERS = '<div class="embers" aria-hidden="true">' + "".join(
    f'<i style="--x:{_rr.uniform(48,96):.0f}%;--s:{_rr.choice([3,3,4,5])}px;--d:{_rr.uniform(4,8):.1f}s;--w:{_rr.uniform(-60,40):.0f}px;animation-delay:-{_rr.uniform(0,8):.1f}s"></i>' for _ in range(22)) + "</div>"
STOCKING = ('<svg viewBox="0 0 40 70" aria-hidden="true"><path d="M20 0v8" stroke="#8C6A3A" stroke-width="1.5"/><path d="M8 18h22v26c0 9-5 15-14 15H8c-6 0-9-4-9-8s3-8 9-8z" fill="#B8322F"/>'
            '<path d="M8 51c-3 0-5 2-5 4" stroke="#fff" stroke-width="2" fill="none" opacity=".35"/><rect x="5" y="8" width="28" height="12" rx="4" fill="#F7EFE3"/></svg>')
home = f"""<section class="hero hero-photo">{uimg("stove", 1600, None, False, "100vw", ' class="hero-bg"')}{EMBERS if XMAS else ""}<p class="hero-credit">Photo: {UNS["stove"][1]} on Unsplash</p><div class="wrap hero-in">
<div class="hero-copy">
<h1>Find a registered chimney sweep near you</h1>
<p class="lede">Nothing beats a real fire, as long as the chimney's been swept. Every sweep here is on a recognised register, and we've looked each one up ourselves. Already lighting the fire this winter? It's not too late to book.</p>
<div class="hero-ctas"><a class="btn ember" href="#sweeps">See the sweeps we've checked</a><a class="btn ghost" href="guides/how-often-should-you-sweep-your-chimney.html">How often to sweep</a></div>
{'<p class="hand-note">Lighting the fire for Christmas Day? Sweeps get busy in December, so book yours soon.</p>' if XMAS else ""}
</div>
{chart()}
</div></section>
{f'<div class="mantel" aria-hidden="true"><span class="stocking s1">{STOCKING}</span><span class="stocking s2">{STOCKING}</span></div>' if XMAS else ""}

<section class="wrap block" id="sweeps" aria-labelledby="sw-h"><div class="sw-intro"><h2 id="sw-h">Registered sweeps we've checked</h2>
<p>{len(S)} so far, each found on its register and checked on {CHECKED}. We started in Sussex and are adding counties across the UK every week: {COUNTY_LINKS}.</p></div>
<ol class="sw-list">{"".join(srow(x) for x in S)}</ol>
<p class="sw-towns">By town: {", ".join(f'<a href="{TOWN_PAGE[t]}">{e(t)}</a>' for t in TOWNS)}</p></section>

<section class="wrap block" id="sweep-prices"><h2>How much does a chimney sweep cost in Sussex?</h2><p>HETAS published a South East regional average of £73 for a standard sweep in its May 2026 survey. Typical UK prices were £60–£85. These are regional benchmarks rather than quotes for specific businesses. Ask about the appliance, flue, any extra work and the certificate before booking. <a href="https://www.hetas.co.uk/consumer/advice-hub/advice-articles/how-much-does-a-chimney-sweep-cost/">Source: HETAS 2026 price guide</a>.</p><h3>More local providers to check</h3><p>These businesses appear on NACS member profiles checked on 7 December 2026. Confirm current membership, service area and availability before booking.</p><ul><li>Hastings: <a href="https://nacs.org.uk/members/paul-boakes-p-boakes-chimney-sweep/">Paul Boakes Chimney Sweeps</a>.</li><li>Lancing: <a href="https://nacs.org.uk/members/mark-burton-sussex-stoves-maintenance/">Sussex Stoves &amp; Maintenance</a>.</li><li>East Grinstead: <a href="https://nacs.org.uk/members/wayne-gladding-i-sweep/">I-Sweep</a>.</li></ul></section>
<section class="wrap block cert-block" aria-labelledby="cert-h"><div class="cert-copy"><h2 id="cert-h">What a proper sweep leaves you with</h2>
<p>A registered sweep doesn't just brush and go. Before you book, check three things:</p>
<ul class="plain-ticks">{"".join(f'<li><b>{e(t)}.</b> {e(x)}</li>' for t, x in CHECKS)}</ul>
<p><a class="textlink" href="guides/what-is-a-chimney-sweep-certificate.html">What a certificate does and doesn't promise</a></p></div>
<figure class="cert" aria-label="An example of the details a sweeping certificate records">
<p class="cert-title">Certificate of chimney sweeping</p>
<dl><div><dt>Address</dt><dd class="blank"></dd></div><div><dt>Date swept</dt><dd class="hand">12 / 12</dd></div>
<div><dt>Appliance and fuel</dt><dd class="hand">Wood burner, logs</dd></div><div><dt>Swept by</dt><dd class="hand">Registered sweep</dd></div>
<div><dt>Next sweep due</dt><dd class="hand">March, while in use</dd></div></dl>
<figcaption>An example of what one records. Keep it with your home paperwork.</figcaption></figure>
</section>

<section class="wrap block"><h2>Check any sweep yourself</h2><p class="lede">If a sweep says they're on a register, you can look them up in a minute.</p>
<div class="table-wrap"><table class="regs-table"><thead><tr><th scope="col">Register</th><th scope="col">What it means</th><th scope="col">Search it</th></tr></thead><tbody>{reg_rows}</tbody></table></div>
<p><a class="textlink" href="guides/chimney-sweep-registers-explained.html">How the registers differ</a></p></section>

<section class="block fire"><div class="wrap fire-in"><div><h2>If your chimney catches fire</h2><p>Advice from West Sussex Fire &amp; Rescue Service.</p></div>
<ol>{"".join(f"<li>{e(x)}</li>" for x in FIRE)}</ol></div></section>

<section class="wrap block"><div class="cta"><div><h2>Are you a registered sweep or stove fitter?</h2><p>Your listing is free. Tell us your register and the towns you cover.</p></div><a class="btn ember" href="list-your-business.html">List your business</a></div></section>"""
write("index.html", page("index.html", "Registered Chimney Sweeps Near You, UK | Sweep & Stove",
      "Find a chimney sweep who's trained, insured and on a recognised register (HETAS, NACS, APICS), plus how often to sweep for every fuel.",
      home, [{"@context": "https://schema.org", "@type": "WebSite", "name": "Sweep & Stove", "url": BASE + "/"}]))

# ---------- listing ----------
def card(s, up=""):
    r = next(x for x in REG if x["id"] == s["register"])
    serv = "".join(f"<li>{e(x)}</li>" for x in s["services"])
    return (f'<article class="card"><div class="card-top"><h3><a class="stretch" href="{up}sweeps/{s["slug"]}.html">{e(s["name"])}</a></h3><span class="badge">{e(r["short"])} member</span></div>'
            f'<p class="where">Covers {e(s["covers"])}</p><ul class="serv">{serv}</ul>'
            f'<p class="site">Website: {e(s["website"])}</p>'
            f'<p class="src">On the <a href="{e(s["source"])}" rel="noopener">{e(r["name"])} register</a>, checked {s.get("checked", CHECKED)}.</p></article>')
def county_list(c):
    SS = COUNTIES[c]; TT = [t for t in TOWNS if TOWN_COUNTY[t] == c]
    lst = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">{e(c)}</li></ol></nav>'
        f'<header class="page-head"><h1>Registered chimney sweeps in {e(c)}</h1>'
        f'<p class="lede">Every sweep here is listed on a recognised register, and we\'ve checked the listing ourselves. We\'re adding {e(c)} sweeps every week as we check them.</p></header>'
        + (f'<div class="towns"><h2>Choose a town</h2><ul>' + "".join(f'<li><a href="{TOWN_PAGE[t]}">{e(t)}</a> <span>{sum(covers(x, t) for x in S)}</span></li>' for t in TT) + '</ul></div>' if TT else "")
        + f'<h2 class="all-h">All registered sweeps we\'ve checked in {e(c)}</h2><div class="cards">' + "".join(card(x) for x in SS) + '</div>'
        + '<aside class="aside"><h2>Can\'t see one near you yet?</h2><p>Search the registers directly. They\'re free to use:</p><ul>' + "".join(f'<li><a href="{e(r["url"])}" rel="noopener">{e(r["name"])}</a></li>' for r in REG) + '</ul>'
        '<p>Whoever you choose, check they\'re insured and ask for a certificate on the day.</p></aside></div>')
    write(COUNTY_PAGE[c], page(COUNTY_PAGE[c], f"Registered Chimney Sweeps in {c} | Sweep & Stove",
          f"Chimney sweeps in {c} who are listed on a recognised register, each checked by hand and dated. Plus how to check any sweep yourself.", lst,
          [{"@context": "https://schema.org", "@type": "ItemList", "name": f"Registered chimney sweeps in {c}", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["name"]} for i, x in enumerate(SS)]}]))
for c in COUNTY_PAGE: county_list(c)

# ---------- guides ----------
def guide(path, title, desc, h1, crumb, body, ld=None):
    write(path, page(path, title, desc, f'<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="index.html">Guides</a></li><li aria-current="page">{e(crumb)}</li></ol></nav><h1>{e(h1)}</h1>{body}<p class="note">Checked {CHECKED}.</p></div>', ld))
QA1 = [("How often should a wood burner be swept?", "West Sussex Fire & Rescue Service advises quarterly while it's in use. HETAS advises at least twice a year."),
       ("How often should a coal fire be swept?", "Twice a year for bituminous house coal, and once a year for smokeless fuel."),
       ("When is the best time to sweep?", "HETAS suggests just before the heating season starts and after a long period without use."),
       ("Can I clean my chimney with a vacuum cleaner?", "No. The fire service says a vacuum cleaner is not enough to clean a chimney.")]
guide("guides/how-often-should-you-sweep-your-chimney.html", "How Often Should You Sweep Your Chimney? By Fuel | Sweep & Stove",
      "How often to sweep a chimney for wood, coal, smokeless fuel, oil and gas, from the fire service and HETAS, and the best time of year to do it.",
      "How often should you sweep your chimney?", "How often",
      '<p class="lede">It depends on what you burn. Wood and house coal leave the most soot and tar, so they need sweeping most often.</p>' + chart() +
      "".join(f"<h2>{e(q)}</h2><p>{e(a)}</p>" for q, a in QA1) +
      '<h2>Why it matters</h2><p>Soot and tar build up in the flue. A regular sweep helps prevent chimney fires, carbon monoxide poisoning and damage to the chimney itself. Fit a carbon monoxide alarm in any room with a fire or stove.</p>', [faq_ld(QA1)])
regs_body = '<p class="lede">A register is the quickest way to know a sweep has been trained and is accountable to someone. These are the ones we check against.</p>' + "".join(
    f'<h2>{e(r["name"])}</h2><p>{e(r["long"])}</p><p><a class="textlink" href="{e(r["url"])}" rel="noopener">Search {e(r["short"])}</a></p>' for r in REG) + \
    '<h2>What every registered sweep should do</h2><ul><li>Show you proof of insurance if you ask.</li><li>Give you a certificate on the day of the sweep.</li><li>Tell you when the next sweep is due.</li></ul>'
guide("guides/chimney-sweep-registers-explained.html", "Chimney Sweep Registers Explained: HETAS, NACS, APICS | Sweep & Stove",
      "What the HETAS, NACS and APICS chimney sweep registers mean, what members must do, and how to check a sweep yourself.",
      "Chimney sweep registers, explained", "Registers", regs_body)
guide("guides/what-is-a-chimney-sweep-certificate.html", "What Is a Chimney Sweep Certificate? | Sweep & Stove",
      "What a chimney sweep certificate is, what it shows, and what it doesn't promise.", "What is a chimney sweep certificate?", "Certificates",
      '<p class="lede">A certificate is the record that your chimney was swept, by whom and when.</p>'
      '<h2>What it shows</h2><p>NACS members must issue a NACS Certificate of Chimney Sweeping for every chimney they clean, on the day, and advise when the next sweep is due. HETAS approved sweeps also give you documentation after the sweep.</p>'
      '<h2>What it doesn\'t promise</h2><p>NACS is clear that its certificate is not a guarantee or warranty that the fireplace, appliance or chimney is safe. It records the sweep.</p>'
      '<h2>Why keep it</h2><p>It\'s your proof of when the chimney was last swept. Keep it with your home paperwork, and check whether your home insurer asks for one.</p>')
guide("guides/chimney-fire-what-to-do.html", "Chimney Fire: What To Do, Step by Step | Sweep & Stove",
      "What to do if your chimney catches fire, from West Sussex Fire & Rescue Service, and how to stop it happening.", "What to do if your chimney catches fire", "Chimney fires",
      '<p class="lede">Always call the fire service, even if the fire seems to be under control. The call is free.</p><ol class="steps">' + "".join(f"<li>{e(x)}</li>" for x in FIRE) + '</ol>'
      '<h2>Preventing a chimney fire</h2><ul><li>Have the chimney swept as often as your fuel needs (<a href="how-often-should-you-sweep-your-chimney.html">see how often</a>).</li><li>Use a fireguard to catch sparks.</li><li>Put the fire out before you go to bed or leave the house.</li><li>Never block air bricks, vents or flues.</li><li>Fit a carbon monoxide alarm and a smoke alarm.</li></ul>')
write("guides/index.html", page("guides/index.html", "Chimney & Stove Guides | Sweep & Stove", "Sweep & Stove's guides to chimney sweeping and stoves.",
      '<div class="wrap prose"><h1>Guides</h1><ul class="guide-list"><li><a href="how-often-should-you-sweep-your-chimney.html">How often should you sweep your chimney?</a></li><li><a href="chimney-sweep-registers-explained.html">Chimney sweep registers, explained</a></li><li><a href="what-is-a-chimney-sweep-certificate.html">What is a chimney sweep certificate?</a></li><li><a href="chimney-fire-what-to-do.html">What to do if your chimney catches fire</a></li></ul></div>'))

# ---------- about, form, privacy, thanks, 404 ----------
write("about.html", page("about.html", "How We Check | Sweep & Stove", "How Sweep & Stove checks chimney sweeps and stove fitters.",
      '<div class="wrap prose"><h1>How we check</h1><p class="lede">We only list sweeps and stove fitters who appear on a recognised register, and we check each listing ourselves.</p>'
      '<h2>Where the information comes from</h2><p>The register a business is on, and what its register entry says, comes from the register itself on the date shown. Anything else, like the towns covered or services, comes from the register entry or the business.</p>'
      '<h2>What we never do</h2><ul><li>We never publish a home address. Most sweeps work from home, so we show only the towns they cover.</li><li>We never list a business we haven\'t found on a register.</li><li>No business can pay to change what we say about it.</li></ul>'
      '<h2>Something wrong?</h2><p>Email rory@sweepandstove.co.uk and we\'ll correct it.</p><h2>Photographs</h2><p>Photos of stoves and fires are free Unsplash photos, not taken at any business we list.</p><ul>' + "".join(f'<li>{e(w)}: {e(who)} on Unsplash</li>' for pid, who, w in UNS.values()) + '</ul></div>'))
write("list-your-business.html", page("list-your-business.html", "List Your Sweeping or Stove Business Free | Sweep & Stove",
      "Registered chimney sweeps and stove fitters anywhere in the UK can be listed on Sweep & Stove for free.",
      '<div class="wrap prose"><h1>List your business, free</h1><p class="lede">If you\'re on a recognised register (HETAS, NACS, APICS or similar), you\'re welcome on Sweep &amp; Stove. It costs nothing.</p>'
      '<form class="form" name="business-listing" method="POST" action="thanks.html" data-netlify="true" netlify-honeypot="company"><input type="hidden" name="form-name" value="business-listing">'
      '<p class="hp"><label>Leave this empty <input name="company" tabindex="-1" autocomplete="off"></label></p>'
      '<label for="b">Business name</label><input id="b" name="business" required><label for="n">Your name</label><input id="n" name="name" required autocomplete="name">'
      '<label for="em">Email</label><input id="em" name="email" type="email" required autocomplete="email"><label for="w">Website</label><input id="w" name="website" type="url" placeholder="https://">'
      '<label for="r">Register(s) you\'re on</label><input id="r" name="register"><label for="t">Towns you cover</label><input id="t" name="towns">'
      '<label for="m">Anything else</label><textarea id="m" name="message" rows="4"></textarea>'
      '<button class="btn ember" type="submit">Send</button><p class="fine">We use these details only to list your business. <a href="privacy.html">Privacy notice</a></p></form></div>'))
write("privacy.html", page("privacy.html", "Privacy Notice | Sweep & Stove", "How Sweep & Stove handles personal information.",
      '<div class="wrap prose"><h1>Privacy notice</h1><p>Sweep &amp; Stove is an independent guide to registered chimney sweeps and stove fitters. Contact: rory@sweepandstove.co.uk.</p>'
      '<h2>What we collect</h2><p>If you send the "List your business" form, we receive what you type: business name, your name, email, website, register, towns and message. We use it only to add or correct your listing and to reply to you. Our lawful basis is legitimate interests.</p>'
      '<h2>Business information</h2><p>Listings come from public registers and from businesses themselves. We do not publish home addresses.</p>'
      '<h2>How long we keep it</h2><p>Form messages are kept for up to two years, then deleted. Ask us at any time to see, correct or delete your information.</p>'
      '<h2>Who we share it with</h2><p>No one, except the services that run the site (Netlify for hosting and forms, Google for email).</p>'
      '<h2>Complaints</h2><p>You can complain to the Information Commissioner\'s Office at ico.org.uk.</p><p class="note">Updated 2 December 2026.</p></div>'))
write("thanks.html", page("thanks.html", "Thank You | Sweep & Stove", "Thanks for getting in touch.", '<div class="wrap prose"><h1>Thank you</h1><p class="lede">We\'ve got your details and will be in touch soon.</p></div>'))
write("404.html", page("404.html", "Page Not Found | Sweep & Stove", "This page doesn't exist.", '<div class="wrap prose"><h1>We can\'t find that page</h1><p><a class="textlink" href="/">Go to the homepage</a></p></div>'))

# ---------- town pages ----------
for t in TOWNS:
    here = [x for x in S if covers(x, t)]
    body = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li><a href="{cpage(t)}">{e(cname(t))}</a></li><li aria-current="page">{e(t)}</li></ol></nav>'
            f'<header class="page-head"><h1>Registered chimney sweeps in {e(t)}</h1><p class="lede">{len(here)} registered sweep{"s" if len(here) != 1 else ""} we\'ve checked {"say they cover" if len(here) != 1 else "says it covers"} {e(t)}. Each is on a recognised register, checked by hand, with the date we checked shown on each listing.</p></header>'
            f'<div class="cards">{"".join(card(x) for x in here)}</div>'
            f'<div class="town-grid"><div><h2>How often to sweep in {e(t)}</h2>{chart()}</div><div><h2>Before you book</h2><ul class="tick">' + "".join(f"<li><b>{e(a)}.</b> {e(b)}</li>" for a, b in CHECKS) +
            f'</ul><p>Can\'t find the right sweep here? Search the registers: ' + ", ".join(f'<a href="{e(r["url"])}" rel="noopener">{e(r["short"])}</a>' for r in REG) + '.</p></div></div></div>')
    write(TOWN_PAGE[t], page(TOWN_PAGE[t], f"Chimney Sweeps in {t}: Registered & Checked | Sweep & Stove",
          f"Registered chimney sweeps covering {t}, each checked against HETAS, NACS or APICS, plus how often to sweep for every fuel.", body,
          [{"@context": "https://schema.org", "@type": "ItemList", "name": f"Registered chimney sweeps in {t}", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["name"]} for i, x in enumerate(here)]}]))

# ---------- one page per sweep ----------
for x in S:
    r = next(q for q in REG if q["id"] == x["register"])
    towns = [t for t in TOWNS if covers(x, t)]
    others = [q for q in S if q["slug"] != x["slug"] and any(covers(q, t) for t in towns)][:4]
    body = (f'<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li><a href="../{COUNTY_PAGE.get(x["county"], "index.html")}">{e(x["county"] if x["county"] in COUNTY_PAGE else "UK")}</a></li><li aria-current="page">{e(x["name"])}</li></ol></nav>'
            f'<div class="biz"><div class="biz-main"><span class="badge">{e(r["short"])} member</span><h1>{e(x["name"])}</h1><p class="lede">Covers {e(x["covers"])}.</p>'
            f'<section class="panel"><h2>Services</h2><ul class="tick">' + "".join(f"<li>{e(v)}</li>" for v in x["services"]) + f'</ul><p class="src">From its <a href="{e(x["source"])}" rel="noopener">{e(r["short"])} register entry</a>, checked {x.get("checked", CHECKED)}. Website: {e(x["website"])}</p></section>'
            + (f'<section><h2>Towns</h2><p>' + ", ".join(f'<a href="../{TOWN_PAGE[t]}">{e(t)}</a>' for t in towns) + '</p></section>' if towns else "") +
            f'<section><h2>Before you book</h2><ul class="tick">' + "".join(f"<li><b>{e(a)}.</b> {e(b)}</li>" for a, b in CHECKS) + '</ul></section></div>'
            f'<aside class="side">{chart()}</aside></div>'
            + (f'<section class="block"><h2>Other registered sweeps nearby</h2><div class="cards">' + "".join(card(q, "../") for q in others) + '</div></section>' if others else "") + '</div>')
    write(f"sweeps/{x['slug']}.html", page(f"sweeps/{x['slug']}.html", f"{x['name']}: {r['short']} Registered Chimney Sweep | Sweep & Stove",
          f"{x['name']} is a {r['short']} registered chimney sweep covering {x['covers']}. Services, register check and what to ask.", body))


# ---------- chimney calendar + dates (added 13 Dec 2026) ----------
import datetime
TODAY = datetime.date.today()
DT = json.load(open(os.path.join(ROOT, "data", "dates.json"), encoding="utf-8"))["items"]
live = sorted([x for x in DT if datetime.date.fromisoformat(x["end"]) >= TODAY], key=lambda x: x["start"])
MONTHS = [("January to February", "Peak burning. If you didn't book in autumn, book now, and book a mid-season sweep if a wood burner is in daily use."),
          ("March to May", "The heating season winds down. A good time for a spring sweep, which clears soot and tar before damp summer air turns it acidic."),
          ("June to August", "The quietest time for sweeps, so dates are easiest to get. Ideal for a sweep, a stove service or fitting a cowl or bird guard."),
          ("September", "Chimney Fire Safety Week, run by HETAS with the Fire Kills campaign, usually falls in early September. Bookings start to climb."),
          ("October to November", "Sweeps' busiest months. Book well ahead, ideally before the clocks go back, so the chimney is swept before you light the first fire."),
          ("December", "Book early in the month if you want a fire for Christmas. Many sweeps are fully booked in the last two weeks.")]
CAL_Q = [("When is the best time to book a chimney sweep?", "HETAS suggests just before the heating season starts and after a long period without use. Summer is usually the easiest time to get a date."),
         ("When is Chimney Fire Safety Week?", "It usually runs in early September. In 2026 it ran from 7 to 13 September."),
         ("Can I still burn wood in my stove?", "Yes. In England the rules restrict what can be sold: small bags of firewood must be certified Ready to Burn, with 20% moisture or less. In a smoke control area you must also use an approved appliance or authorised fuel."),
         ("How do I know if I live in a smoke control area?", "Your district or borough council keeps the map. Search its website for 'smoke control area'.")]
items = "".join(f'<li class="date-item"><h3>{e(x["title"])}</h3><p class="when">{e(x["when"])}</p><p>{e(x["text"])}</p><p class="src">Source: <a href="{e(x["url"])}" rel="noopener">{e(x["src"])}</a>, checked {e(x["checked"])}.</p></li>' for x in live)
body = ('<div class="wrap prose"><nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li aria-current="page">When to book</li></ol></nav>'
        '<h1>When to book a chimney sweep</h1><p class="lede">A month-by-month guide to the sweeping year, plus the dates and rule changes that matter if you have an open fire or a stove.</p>'
        '<h2>The sweeping year</h2><dl class="cal">' + "".join(f'<div><dt>{e(m)}</dt><dd>{e(t)}</dd></div>' for m, t in MONTHS) + '</dl>'
        + (f'<h2>Dates and rules to know</h2><ul class="date-list">{items}</ul>' if live else "")
        + '<h2>Common questions</h2>' + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in CAL_Q)
        + '<h2>Ready to book?</h2><p><a class="btn ember" href="registered-chimney-sweeps-sussex.html">Find a registered sweep</a></p>'
        f'<p>Also see <a href="guides/how-often-should-you-sweep-your-chimney.html">how often to sweep, by fuel</a> and <a href="guides/chimney-fire-what-to-do.html">what to do in a chimney fire</a>.</p><p class="note">Checked {CHECKED}.</p></div>')
write("chimney-sweeping-calendar.html", page("chimney-sweeping-calendar.html", "When to Book a Chimney Sweep: Month by Month (UK) | Sweep & Stove",
      "The best time to book a chimney sweep in the UK, month by month, plus Chimney Fire Safety Week and the Ready to Burn and smoke control rules.", body, [faq_ld(CAL_Q)]))

urls = ["", "chimney-sweeping-calendar.html"] + [v for v in COUNTY_PAGE.values()] + [ "guides/", "guides/how-often-should-you-sweep-your-chimney.html", "guides/chimney-sweep-registers-explained.html",
        "guides/what-is-a-chimney-sweep-certificate.html", "guides/chimney-fire-what-to-do.html", "about.html", "list-your-business.html"] + list(TOWN_PAGE.values()) + [f"sweeps/{x['slug']}.html" for x in S]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{BASE}/{u}</loc><lastmod>2026-12-02</lastmod></url>" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print("built:", len(S), "sweeps")
