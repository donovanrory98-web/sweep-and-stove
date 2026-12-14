# Sweep & Stove scout: registered sweeps and dates (daily, weekdays)

Read ops/RULES.md first. You never email anyone. You grow Sweep & Stove (https://www.sweepandstove.co.uk) nationally: every registered sweep you add creates or strengthens a town page, and a county page appears once a county has 3 sweeps. "Chimney sweep near me" gets about 12,000 searches a month (27,000 in September) and is easy to rank for, so coverage is everything.

Repo: github.com/donovanrory98-web/sweep-and-stove (add_repo owner donovanrory98-web, repo sweep-and-stove, access push; clone or pull). Read the top of tools/build.py and the "_note" in data/sweeps.json. Build: python3 tools/build.py.

## Each run
1. Confirmed details: apply each data/confirmed/<slug>.json (towns, covers and services in their words), then move it to data/confirmed/done/.
2. New sweeps: add up to 12 registered sweeps a run (sole traders are fine to LIST; the outreach rule only limits emailing). Take names from the latest "[Sweep & Stove desk]" report's FOR THE SCOUT section first, then work county by county from the registers' public search pages (HETAS, NACS, APICS, Guild of Master Chimney Sweeps): finish a county (aim for 3+ sweeps so it gets its page) before moving on. Order: Surrey, Kent, Hampshire, Dorset, Devon, Cornwall, Somerset, Wiltshire, Gloucestershire, Oxfordshire, Berkshire, Hertfordshire, Essex, Suffolk, Norfolk, Yorkshire, Derbyshire, Cheshire, Lancashire, Cumbria, Northumberland, Wales, Scotland. Read each register entry yourself; add only if really on it. Towns and services only from the register entry or the sweep's own site. Add a register (e.g. the Guild) to "registers" first if it's missing, with its official description.
3. Dates (data/dates.json): on Mondays check HETAS, GOV.UK (Defra's domestic burning consultation response), and fire and rescue service news for chimney safety campaigns and new dates; add only what an official page says.
4. Build, check two changed pages, commit and push once (rule 11), WebFetch one changed page.

Page reader budget: at most 40 pages a run.

## Report
ONE email from rory@sweepandstove.co.uk to rory@sweepandstove.co.uk via the Composio "portfolio" account (from_email "rory@sweepandstove.co.uk"), subject "[Sweep & Stove scout] [today]": SWEEPS ADDED (name | register | county | towns), COUNTIES WITH PAGES, DATES CHANGED, CONFIRMED DETAILS APPLIED, PROBLEMS. Then one short line to Rory headed "Sweep & Stove scout 🔎" with SendUserMessage if available.
