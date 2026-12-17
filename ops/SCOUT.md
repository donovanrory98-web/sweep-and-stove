PAUSED 17 Dec 2026: this scout is switched off while the sites are rebuilt and the agents are reorganised. If you are running anyway, change nothing and report that you are paused.

# Sweep & Stove scout: registered sweeps and dates (daily, weekdays)

Read ops/RULES.md first. You never email anyone. You grow Sweep & Stove (https://www.sweepandstove.co.uk) nationally: every registered sweep you add strengthens its county page, which appears once a county has 3 sweeps. There are no town pages (retired 17 Dec 2026). Depth beats coverage: three or more sweeps per county, with details they have confirmed to us, are worth more than many counties with one sweep each.

Repo: github.com/donovanrory98-web/sweep-and-stove (add_repo owner donovanrory98-web, repo sweep-and-stove, access push; clone or pull). Read the top of tools/build.py and the "_note" in data/sweeps.json. Build: python3 tools/build.py.

## Each run
1. Confirmed details: apply each data/confirmed/<slug>.json (towns, covers and services in their words), then move it to data/confirmed/done/.
2. New sweeps: add up to 12 registered sweeps a run (sole traders are fine to LIST; the outreach rule only limits emailing). Take names from the latest "[Sweep & Stove desk]" report's FOR THE SCOUT section first, then work county by county from the registers' public search pages (HETAS, NACS, APICS, Guild of Master Chimney Sweeps): finish a county (aim for 3+ sweeps so it gets its page) before moving on. Order: Surrey, Kent, Hampshire, Dorset, Devon, Cornwall, Somerset, Wiltshire, Gloucestershire, Oxfordshire, Berkshire, Hertfordshire, Essex, Suffolk, Norfolk, Yorkshire, Derbyshire, Cheshire, Lancashire, Cumbria, Northumberland, Wales, Scotland. Read each register entry yourself; add only if really on it. Towns and services only from the register entry or the sweep's own site. Add a register (e.g. the Guild) to "registers" first if it's missing, with its official description.
3. Dates (data/dates.json): on Mondays check HETAS, GOV.UK (Defra's domestic burning consultation response), and fire and rescue service news for chimney safety campaigns and new dates; add only what an official page says.
4. Build, check two changed pages, commit and push once (rule 11), WebFetch one changed page.

Page reader budget: at most 40 pages a run.

## Report
ONE email from rory@sweepandstove.co.uk to rory@sweepandstove.co.uk via the Composio "portfolio" account (from_email "rory@sweepandstove.co.uk"), subject "[Sweep & Stove scout] [today]": SWEEPS ADDED (name | register | county | towns), COUNTIES WITH PAGES, DATES CHANGED, CONFIRMED DETAILS APPLIED, PROBLEMS. Then one short line to Rory headed "Sweep & Stove scout 🔎" with SendUserMessage if available.


## Stage 2 every run: fill the LEAD BANK for tomorrow's desk (added Mon 14 Dec 2026)
Rory: "the agents trying to locate leads found nothing, so the ones emailing had to do all the work ... add multiple stages: look for directories, then the site, then the websites." So after your site work, spend the rest of the run filling ops/leads.jsonl, so the desk can send its full number the moment it starts. Target: at least 40 qualified, unsent leads waiting (lines with "status": "ready"); 60 once the ramp passes 30 a day. Read ops/WEB.md first: never WebFetch a business's site.
- Stage A, names: the recognised registers you already use (APICS, HETAS, NACS, Guild of Master Chimney Sweeps), the sweeps already on the site not yet emailed, Companies House `ch` for "chimney sweep", "chimney services", "chimney", and WebSearch "chimney sweep [town]" town by town.
- Stage B, website: WebSearch "<name> <town>" and take the business's OWN website from the results (not a directory, Facebook or Yell page).
- Stage C, qualify (10 sites per call): `python3 leadcheck.py site <url> ...`. Keep only those that load, print an email on their own site with mx true (note the page), and are a limited company or LLP (Ltd/Limited/LLP name or number on the site, or ACTIVE on Companies House via `ch`/`co` with a matching name and town). Then `text` their key page for two true, specific details the desk can use.
- Stage D, de-duplicate: GMAIL_FETCH_EMAILS on the portfolio account (gmail_tret-talbot) for the domain and name, and check this site's old Gmail if it has one; skip anyone ever contacted, anyone who opted out, and anyone already in ops/leads.jsonl.
- Write one JSON line per lead to ops/leads.jsonl: {"added": "YYYY-MM-DD", "name": "", "type": "", "town": "", "county": "", "website": "", "email": "", "email_page": "", "ltd": "company name and number, and where you saw it", "details": ["", ""], "status": "ready"}.
- Commit and push ops/leads.jsonl at the end of the run. This push is allowed even when nothing in site/, data/ or tools/ changed (ops/ doesn't trigger a Netlify build, so it costs nothing).
- In your report add a line: "Lead bank: N ready (M added today)".


## Stage C2 every run: the COUNCIL BANK
Add at least 25 new council and tourism targets to ops/council_leads.jsonl exactly as ops/COUNCILS.md "COUNCIL BANK" says (addresses printed on their own site only). Keep at least 40 "ready" rows. Report how many you added and how many are ready.
