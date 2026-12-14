"""legal.py - privacy notice and terms of use bodies, shared by every site in the portfolio.
Usage: from legal import privacy_html, terms_html
  privacy_html(site, domain, email, what, sources, forms, extra="")
  terms_html(site, domain, email, what, checks, extra="")
Returns inner HTML (h1 + sections). Plain English, UK GDPR / PECR aware. Updated 14 Dec 2026.
"""
UPDATED = "14 December 2026"

def privacy_html(site, domain, email, what, sources, forms, extra="", **_):
    return f"""<h1>Privacy notice</h1>
<p class="lede">How {site} uses personal information, in plain English.</p>
<h2>Who we are</h2>
<p>{site} ({domain}) is {what}. It is run by Rory, an independent publisher based in England, who is the data controller for the information described here. Contact: <strong>{email}</strong>.</p>
<h2>Information about businesses and their staff</h2>
<p>Our listings are built from {sources}. Some of that information can identify a person, for example a named contact or a work email address. We use it to publish accurate listings and to contact businesses about their own listing. We do not publish home addresses or personal phone numbers.</p>
<p>When we email a business for the first time we use only an address printed on that business's own website, and only where the business is a limited company, LLP, charity or public body. Every email says how to opt out, and if you ask us not to contact you again we record that and never email you again.</p>
<p><strong>Lawful basis:</strong> legitimate interests, namely publishing an accurate, free guide for the public and keeping each business's information correct. You have the right to object at any time; just email us.</p>
<h2>Information you send us</h2>
<p>{forms} We use what you send only for the purpose you sent it, and to reply to you. Lawful basis: your request (and, for businesses, legitimate interests).</p>
{extra}
<h2>Cookies and analytics</h2>
<p>We don't use advertising cookies or sell data. The site's hosting provider keeps short-lived technical logs (such as IP addresses) to keep the site secure and working. Anything a page remembers for you, like a saved shortlist, stays in your own browser.</p>
<h2>Who we share it with</h2>
<p>We never sell personal information. We use a small number of service providers who process it for us under contract: Netlify (website hosting and forms), Google Workspace (email), GitHub (where the site's files are kept) and Composio (sending and organising our email). Some of these are based in the United States; transfers are covered by the UK's data bridge or standard contractual clauses. We may also share information if the law requires it.</p>
<h2>How long we keep it</h2>
<p>Business listing information is kept while the listing is live and for up to two years after it is removed. Email correspondence and form messages are kept for up to two years, then deleted. Opt-out records are kept indefinitely so that we can honour them.</p>
<h2>Your rights</h2>
<p>You can ask to see the information we hold about you, to correct it, to delete it, to restrict or object to how we use it, or to receive a copy. Email {email} and we will reply within one month. If you are unhappy with how we have handled your information, you can complain to the Information Commissioner's Office at ico.org.uk or on 0303 123 1113.</p>
<h2>Children</h2>
<p>{site} is not aimed at children and we do not knowingly collect information from anyone under 16.</p>
<h2>Changes</h2>
<p>We will update this notice if anything changes, and show the date below. See also our <a href="terms.html">terms of use</a>.</p>
<p class="note">Last updated {UPDATED}.</p>"""


def terms_html(site, domain, email, what, checks, extra="", **_):
    return f"""<h1>Terms of use</h1>
<p class="lede">The ground rules for using {site}, in plain English.</p>
<h2>About these terms</h2>
<p>{site} ({domain}) is {what}, run by Rory, an independent publisher based in England (contact: <strong>{email}</strong>). By using the site you accept these terms. If you don't agree, please don't use the site.</p>
<h2>Information on the site</h2>
<p>{checks} We work hard to keep every page accurate, but details such as opening times, prices, dates, availability, licences and registrations can change without notice. The site is for general information only: always check the important details directly with the business, venue or organiser before you book, travel or rely on them.</p>
<h2>No endorsement</h2>
<p>A listing is not a recommendation, guarantee or endorsement of any business, and we are not a party to any booking, contract or arrangement you make with one. Any dispute about goods or services is between you and that business.</p>
{extra}
<h2>Listings for businesses</h2>
<p>Being listed on {site} is free. We may add, edit, update or remove any listing at our discretion, for example to keep it accurate. If you run a listed business and anything is wrong, or you would like your listing removed, email {email} and we will act promptly. If you send us text, photos or other material for your listing, you confirm you have the right to share it and give us a free, non-exclusive licence to publish it on the site, with credit where you ask for it.</p>
<h2>Links to other websites</h2>
<p>We link to other websites for your convenience. We don't control them and aren't responsible for their content, availability or privacy practices.</p>
<h2>Using our content</h2>
<p>The site's design, text and compilations are ours unless stated otherwise. You are welcome to link to any page and to quote short extracts with a link back. Please don't copy the site wholesale, scrape it at scale, or present it as your own.</p>
<h2>Our liability</h2>
<p>We provide the site free of charge and "as is". To the extent the law allows, we are not liable for any loss arising from your use of the site or your reliance on information on it, or from the site being unavailable. Nothing in these terms limits liability that cannot be limited by law, such as for death or personal injury caused by negligence, or for fraud.</p>
<h2>Privacy</h2>
<p>How we use personal information is explained in our <a href="privacy.html">privacy notice</a>.</p>
<h2>Changes and law</h2>
<p>We may update these terms from time to time; the date below shows the latest version. These terms are governed by the law of England and Wales, and the courts of England and Wales have jurisdiction.</p>
<p class="note">Last updated {UPDATED}.</p>"""


SITES = {
 "thatch-and-trail": dict(site="Thatch &amp; Trail", domain="thatchandtrail.com", email="rory@thatchandtrail.com",
   what="a free, independent guide to days out at vineyards, farm shops and pick-your-own farms across England and Wales",
   sources="the businesses' own websites, information businesses send us themselves, and public sources such as WineGB and Companies House",
   forms="If you email us, or a business replies to us with details or photos for its page, we receive what you send.",
   checks="Pages marked estate-verified or checked with the farm contain details the business itself confirmed to us; other details come from the business's own website.",
   extra_terms="<h2>Alcohol</h2><p>Vineyard visits, tastings and wine purchases are for adults aged 18 or over. Please drink responsibly and never drink and drive.</p>"),
 "wattwell": dict(site="Wattwell", domain="wattwell.co.uk", email="rory@wattwell.co.uk",
   what="a free, independent guide to heat pumps, solar panels and home batteries, including grants and installers",
   sources="the businesses' own websites, public registers such as the MCS installer register, Companies House, and official sources such as Ofgem and GOV.UK",
   forms="If you email us we receive what you send. When quote requests open, a request will include what you type, such as your name, email, town and details of your home, and we will say clearly who it is passed to before you send it.",
   extra_privacy="<h2>Photos and maps</h2><p>Some photographs load from Unsplash's image servers and the home page map loads its background from OpenStreetMap's tile servers. Those services see the same basic request information any website does.</p>",
   checks="Grant and scheme information comes from official sources and shows when we last checked it. Installer details come from public registers and the installers' own websites.",
   extra_terms="<h2>Not advice</h2><p>Nothing on Wattwell is financial, technical or legal advice for your particular home. Always get a survey and quotes from a qualified, certified installer, and check scheme rules with the official body before you commit.</p>"),
 "aisle-and-acre": dict(site="Aisle &amp; Acre", domain="aisleandacre.co.uk", email="rory@aisleandacre.co.uk",
   what="a free, independent guide to wedding venues and wedding fairs and open days in the UK",
   sources="the venues' own websites, information venues send us themselves, councils' public lists of approved ceremony venues, and Companies House",
   forms="If you send an enquiry to a venue through our site we receive your names, email address, wedding date, guest numbers and message, and pass them to that venue only. If a venue contacts us we receive the venue name, a contact name, an email address and a message. Couples' enquiries are kept for twelve months.",
   checks="Venue details and open-day dates come from each venue's own website or from the venue directly.",
   extra_terms=""),
 "pawsfold": dict(site="Pawsfold", domain="pawsfold.co.uk", email="rory@pawsfold.co.uk",
   what="a free, independent guide to licensed kennels, catteries, puppy yoga providers and dog events in the UK",
   sources="councils' public animal activity licence registers, the businesses' own websites, information businesses send us themselves, and Companies House",
   forms="If you send the List your business form or the workplace enquiry form, we receive what you type: names, email, organisation, website, town, dates and message.",
   checks="Licence details show whether we confirmed them on the council's public register or whether the business states them on its own website; star ratings are the council's.",
   extra_terms="<h2>Animal welfare</h2><p>Always ask to see a business's current animal activity licence before you book, and visit in person if you can. A licence or star rating shows a council inspection at a point in time; it is not our assessment of the business.</p>"),
 "sweep-and-stove": dict(site="Sweep &amp; Stove", domain="sweepandstove.co.uk", email="rory@sweepandstove.co.uk",
   what="a free, independent guide to registered chimney sweeps in the UK",
   sources="recognised chimney sweep registers, the businesses' own websites, information businesses send us themselves, and Companies House",
   forms="If you send the List your business form, we receive what you type: names, email, business, website, town and message.",
   checks="Every sweep is listed only after we have read its entry on a recognised register.",
   extra_terms="<h2>Safety</h2><p>Nothing on Sweep &amp; Stove is a substitute for a qualified sweep or installer. In a chimney fire, get everyone out and call 999.</p>"),
 "cast-and-creel": dict(site="Cast &amp; Creel", domain="castandcreel.co.uk", email="rory@castandcreel.co.uk",
   what="a free, independent guide to day-ticket fishing lakes and fisheries in the UK",
   sources="the fisheries' own websites, information fisheries send us themselves, and Companies House",
   forms="If you send the List your fishery form, we receive what you type: names, email, fishery, website, town and message.",
   checks="Ticket prices, rules and opening details come from each fishery's own website or from the fishery directly.",
   extra_terms="<h2>Rod licences and safety</h2><p>Anyone aged 13 or over fishing for freshwater fish in England needs a valid Environment Agency rod licence. Follow each fishery's rules, and take care near water.</p>"),
}
