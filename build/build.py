"""Generate the Kalyani Boat Service website into site/.

Edit the details below (contacts, tours, prices), then run:
    python3 build/build.py
and upload the contents of site/ to public_html on Hostinger.
Needs Python 3.8+ and Pillow (for image sizes): pip install pillow

Content rule: everything below comes from the client (price sheet, phone numbers, email, photos).
Anything not confirmed by the client is listed in README.md under "Still to confirm" and kept off the site.
"""
import datetime
import json
from html import escape
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site"

# ---------------------------------------------------------------- business details (from the client)
SITE = {
    "name": "Kalyani Boat Service",
    "url": "https://alleppeyshikaratours.com",
    "phones": ["+91 98473 86262", "+91 97477 98412"],
    "whatsapp": "919847386262",  # country code + number, no + or spaces
    "email": "alleppeyshikaratours@gmail.com",
    "jetty": "Rajiv Boat Jetty, Alappuzha",
    # from the client's old website, alleppeyboatcruise.com
    "address": "Near Haveli Backwater Resort, Finishing Point Road, Boat Jetty Road, near Rajiv Boat Jetty, Alappuzha, Kerala 688013",
    "maps": "https://maps.app.goo.gl/ZbawFzpeCpkCUe2q6",
    "facebook": "https://www.facebook.com/share/1GCZcRCwyP/",
    "instagram": "https://www.instagram.com/k_a_lya_ni__",
    # paste the client's review page links here; the Reviews section shows only when at least one is set
    "google_reviews": "https://g.co/kgs/qvoXvW",
    "ga4": "G-1MRZT56ZF6",
    # Google Search Console: paste only the content="..." value of Google's HTML tag; it is then added to every page
    "google_verification": "",  # Google Analytics 4 measurement ID (client's account)
    "google_rating": "4.8",  # as shown on the Google listing, Nov 2026; update if it changes
    # as shown on the Tripadvisor listing, Nov 2026; update if they change
    "tripadvisor_rating": "4.8",
    "tripadvisor_reviews": 13,
    "tripadvisor_rank": "#21 of 103 Boat Tours & Water Sports in Alappuzha",
    "since": 2010,  # from the client's Tripadvisor listing: "We operate Kalyani Boat Service since 2010"
    "tripadvisor_write": "https://www.tripadvisor.in/UserReviewEdit-g608471-d10492322-Kalyani_Boat_Service-Alappuzha_Alappuzha_District_Kerala.html",
    "tripadvisor": "https://www.tripadvisor.in/Attraction_Review-g608471-d10492322-Reviews-Kalyani_Boat_Service-Alappuzha_Alappuzha_District_Kerala.html",
}

# ---------------------------------------------------------------- routes (from the client's price sheet, updated Nov 2026)
# The Snake Boat model (Chambakulam Chundan) stop is skipped on every route, as the client asked.
JETTY, SBR_START, SBR_FINISH = "Rajiv Boat Jetty", "Snake Boat Race starting point", "Snake Boat Race finishing point"
LAKE, SAI, BACK = "Vembanad Lake", "SAI (Sports Authority of India)", "Back to Rajiv Boat Jetty"
BASE = [JETTY, SBR_START, SBR_FINISH, LAKE, SAI, "C Block", "Vilakkumaram", BACK]
ROUTES = {
    "base": BASE,
    "half": [JETTY, SBR_START, SBR_FINISH, LAKE, SAI, "C Block", "Kainakary", "Chavara Bhavan", "Vattakayal", "Pallathurthi", "Vilakkumaram", BACK],
    "full": [JETTY, SBR_START, SBR_FINISH, LAKE, SAI, "Panakkal canal", "Narrow canals", "Paddy cultivation below sea level", "Kavangal temples",
             "Duck farming", "Fish hatchery", "Kainakary", "Chavara Bhavan", "Vattakayal", "Pallathurthi", "Vilakkumaram", BACK],
    "lunch": [JETTY, SBR_START, "Azhikkal canal", "Panakkal lake", SBR_FINISH, LAKE, SAI, "Vilakkumaram", "Zero jetty", BACK],
    "sunset": [JETTY, SBR_START, SBR_FINISH, LAKE, SAI, "Panakkal canal", "Vilakkumaram", BACK],
}
# every place a guest can see, for the "at a glance" list on the home page
PLACES = []
for _r in ROUTES.values():
    for _s in _r:
        if _s not in PLACES and _s not in (JETTY, BACK):
            PLACES.append(_s)
# destinations that belong in the places list but are not one stop on a route
for _extra, _after in (("Kuttanad view point", "Vembanad Lake"), ("Kainakary view point", "Kainakary")):
    if _extra not in PLACES:
        PLACES.insert(PLACES.index(_after) + 1 if _after in PLACES else len(PLACES), _extra)
MIN_HOURS = 3

# ---------------------------------------------------------------- tours (from the client's price sheet, updated Nov 2026)
# start/end are hours (15.5 = 3:30 pm); price is for a couple; extra is per extra person per hour.
TOURS = [
    dict(slug="sunrise-cruise", name="Sunrise Cruise", start=6, end=9, hours=3, price=2000, extra=150, extra_food=250,
         sky="pulari", part="morning", img="deck-front", route="base", includes=["Tea or coffee", "Mineral water"],
         lead="Sunrise on Vembanad Lake, past the Snake Boat Race track. Tea or coffee and mineral water on board.",
         title="Sunrise Shikara Cruise in Alleppey"),
    dict(slug="half-day-tour", name="Half Day Tour", start=8, end=12, hours=4, price=2800, extra=150, extra_food=250,
         sky="pakal", part="morning", img="shikara-kalyani", route="half", includes=["Breakfast", "Tea or coffee", "Mineral water"],
         lead="Four hours out to Kainakary, Chavara Bhavan, Vattakayal and Pallathurthi, with breakfast on board.",
         title="Half Day Shikara Tour with Breakfast"),
    dict(slug="full-day-tour", name="Full Day Tour", start=9, end=15, hours=6, price=4000, extra=150, extra_food=250,
         sky="pakal", part="morning", img="chairs-pink", route="full", includes=["Lunch", "Fruits", "Mineral water"],
         lead="Six hours through Panakkal canal, narrow canals, paddy fields below sea level, temples, duck farming and villages.",
         title="Full Day Shikara Tour in Alleppey"),
    dict(slug="breakfast-cruise", name="Breakfast Cruise", start=9, end=12, hours=3, price=2000, extra=150, extra_food=250,
         sky="pakal", part="morning", img="deck-sofa", route="base", includes=["Breakfast", "Tea or coffee", "Mineral water"],
         lead="The classic route from 9 am to noon, with breakfast on board.",
         title="Breakfast Shikara Cruise in Alleppey"),
    dict(slug="lunch-cruise", name="Lunch Cruise", start=12, end=15, hours=3, price=2100, extra=150,
         sky="pakal", part="afternoon", img="lunch-banana-leaf", route="lunch", includes=["Traditional Kerala lunch (veg)"],
         lead="Noon to 3 pm through Azhikkal canal and Panakkal lake to Vembanad Lake, with a traditional Kerala lunch on board.",
         title="Lunch Cruise by Shikara with Kerala Lunch"),
    dict(slug="sunset-cruise", name="Sunset Cruise", start=15.5, end=18.5, hours=3, price=1900, extra=150,
         sky="anthi", part="evening", img="shikara-sunset-bow", route="sunset", includes=["Tea or coffee with snacks"],
         lead="Sunset over Vembanad Lake, by way of Panakkal canal, with evening tea or coffee and snacks.",
         title="Sunset Shikara Cruise on Vembanad Lake"),
    dict(slug="regular-cruise", name="Regular Cruise", start=None, end=None, hours=3, price=1800, extra=150,
         sky="kayal", part="any", img="guests-bow", route="base", includes=["Shikara ride only, no food"],
         lead="Any three hours you choose, on the classic route. Boat ride only, no food.",
         title="3-Hour Shikara Cruise at Your Own Time"),
]
PARTS = [("all", "All"), ("morning", "Morning"), ("afternoon", "Afternoon"), ("evening", "Evening"), ("any", "Any time")]


def clock(h):
    hh, mm = int(h), int(round((h - int(h)) * 60))
    ap = "am" if hh < 12 else "pm"
    return f"{(hh - 1) % 12 + 1}:{mm:02d} {ap}"


for t in TOURS:
    t["time"] = t.get("time_label") or (f"{clock(t['start'])} – {clock(t['end'])}" if t["start"] is not None else "Any 3 hours")
    t["hhmm"] = f"{int(t['start']):02d}:{int(round((t['start'] % 1) * 60)):02d}" if t["start"] is not None else "Any time"
TOUR = {t["slug"]: t for t in TOURS}
FROM = min(t["price"] for t in TOURS)
FOOD_TOURS = [x["name"] for x in TOURS if x.get("extra_food")]
EXTRA_RULE = "₹150 per person per hour, or ₹250 per person per hour with food on the " + ", ".join(FOOD_TOURS[:-1]) + " and " + FOOD_TOURS[-1]


def inr(v):
    s = str(v)
    return "₹" + (s[:-3] + "," + s[-3:] if len(s) > 3 else s)


# ---------------------------------------------------------------- photos (the client's)
CAPTIONS = {
    "shikara-sunset-bow": "Sunset from the bow of a Kalyani shikara",
    "shikara-kalyani": "The Kalyani shikara at the jetty",
    "deck-sofa": "Front deck under the canopy",
    "deck-front": "Looking out from the shikara deck",
    "deck-yellow": "The front deck",
    "chairs-green": "Chairs under the canopy",
    "guests-bow": "Guests on the front deck",
    "deck-pink": "On board a Kalyani shikara",
    "chairs-pink": "Seating on board",
    "kayak-rainbow": "Kayaking",
    "kayak-sunset-solo": "Kayaking at sunset",
    "kayak-canal": "Kayaking",
    "kayak-sunrise-group": "Kayaking at sunrise",
    "kayak-sunset-group": "Kayaks at sunset",
    "kayak-trees": "Kayaking",
    "guests-seated": "Guests on board a Kalyani shikara",
    "group-bow": "Guests on the front deck",
    "family-sunset": "A family on the deck at sunset",
    "lunch-banana-leaf": "Kerala lunch on a banana leaf",
    "canoeing": "Canoeing in a village canal",
    "speedboat": "Speedboat on the backwaters",
    "shikara-jetty-wide": "Kalyani shikara at the jetty",
    "seating-interior": "Seating under the canopy",
}
DIMS = {}
for f in (OUT / "assets/img").glob("*-lg.webp"):
    DIMS[f.name[:-8]] = Image.open(f).size


def img(name, alt=None, sizes="(max-width: 820px) 100vw, 50vw", eager=False, pos=None, cls=""):
    w, h = DIMS[name]
    style = f' style="object-position:{pos}"' if pos else ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="assets/img/{name}-lg.webp" srcset="assets/img/{name}-sm.webp 640w, assets/img/{name}-lg.webp {w}w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{escape(alt if alt is not None else CAPTIONS[name])}" {load}{style}>')


# ---------------------------------------------------------------- shared pieces
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s1 2.6 1.1 2.7c.1.2 1.9 2.9 4.6 4 1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>'
MAIL_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16v12H4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M4 7l8 6 8-6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
BOOK = "Hi Kalyani Boat Service! I'd like to book a shikara ride."
NAV = [("tours.html", "Tours"), ("kayaking.html", "Kayaking & more"), ("gallery.html", "Gallery"), ("contact.html", "Contact")]


def mail(label="Email us", cls="btn btn--ghost", subject="Shikara booking enquiry"):
    from urllib.parse import quote
    return f'<a class="{cls}" href="mailto:{SITE["email"]}?subject={quote(subject)}">{MAIL_ICON}<span>{label}</span></a>'


def wa(msg, label="Book on WhatsApp", cls="btn btn--coral"):
    return f'<a class="{cls}" href="contact.html" data-wa="{escape(msg)}">{WA_ICON}<span>{label}</span></a>'


def header(current):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if h == current else ""}>{n}</a>' for h, n in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">
  <a class="logo" href="index.html" aria-label="Kalyani Boat Service, home"><span class="script">Kalyani</span><small>Boat Service</small></a>
  <nav class="nav" id="nav" aria-label="Main">{links}</nav>
  <div class="bar__end">{wa(BOOK, "Book", "btn btn--ink btn--sm")}<button class="menu" aria-label="Menu" aria-expanded="false" aria-controls="nav"><span></span><span></span></button></div>
</div></header>'''


def footer(path=""):
    tt = next((x for x in TOURS if x["slug"] + ".html" == path), None)
    dock = f"<b>{inr(tt['price'])}</b><small>for two · {tt['hours']} hours</small>" if tt else f"<b>From {inr(FROM)}</b><small>for two · 3 hours</small>"
    tours = "".join(f'<li><a href="{t["slug"]}.html">{t["name"]}</a></li>' for t in TOURS)
    phones = "".join(f'<li><a href="tel:{p.replace(" ", "")}">{p}</a></li>' for p in SITE["phones"])
    return f'''<footer class="foot"><div class="wrap">
  <div class="foot__cta"><h2>Ready when <span class="grad grad--anthi">you are.</span></h2><div class="acts" style="margin-top:0">{wa(BOOK, "Chat on WhatsApp", "btn btn--coral btn--lg")}{mail("Email us", "btn btn--ghost btn--lg")}</div></div>
  <div class="foot__grid">
    <div><a class="logo" href="index.html"><span class="script">Kalyani</span><small>Boat Service</small></a><p class="mut" style="margin-top:12px">Shikara tours and kayaking from {SITE["jetty"]}, since {SITE["since"]}.</p></div>
    <div><h4>Tours</h4><ul>{tours}</ul></div>
    <div><h4>Contact</h4><ul>{phones}<li><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></li><li><a href="{SITE["maps"]}" target="_blank" rel="noopener">{SITE["address"]}</a></li></ul></div>
    <div><h4>More</h4><ul><li><a href="kayaking.html">Kayaking &amp; more</a></li><li><a href="gallery.html">Gallery</a></li><li><a href="terms.html">Booking terms</a></li><li><a href="privacy.html">Privacy</a></li><li><a href="{SITE["instagram"]}" target="_blank" rel="noopener">Instagram</a></li><li><a href="{SITE["facebook"]}" target="_blank" rel="noopener">Facebook</a></li></ul></div>
  </div>
  <p class="foot__base">© <span id="year">2026</span> Kalyani Boat Service, Alleppey</p>
</div></footer>
<div class="dock" id="dock"><span class="dock__txt">{dock}</span><span class="dock__acts">{mail("", "dock__mail")}{wa(BOOK, "Chat", "btn btn--coral btn--sm")}</span></div>
<div class="fab" id="fab">{mail("", "fab__btn fab__btn--mail")}{wa("Hi Kalyani Boat Service! I have a question about your boat tours.", "", "fab__btn fab__btn--wa")}</div>'''


def page(path, title, desc, body, current=None, scripts="", schema=None, og="og-image.jpg", noindex=False, base=False):
    url = SITE["url"] + "/" + ("" if path == "index.html" else path)
    ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ""
    if path == "index.html":
        ld += '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"], "url": SITE["url"], "inLanguage": "en-IN"}, ensure_ascii=False) + "</script>"
    elif not noindex:
        trail = [("Home", SITE["url"] + "/")]
        if path in {x["slug"] + ".html" for x in TOURS}:
            trail.append(("Tours", SITE["url"] + "/tours.html"))
        trail.append((title.split(" | ")[0].replace("&amp;", "&"), url))
        ld += '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)]}, ensure_ascii=False) + "</script>"
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>document.documentElement.classList.add("js")</script>
{'<base href="/">' if base else ""}<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
{robots}<link rel="canonical" href="{url}">
{f'<meta name="google-site-verification" content="{escape(SITE["google_verification"])}">' if SITE["google_verification"] else ""}
<meta property="og:type" content="website"><meta property="og:site_name" content="Kalyani Boat Service">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE["url"]}/assets/img/{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Sunset from the bow of a Kalyani shikara on Vembanad Lake">
<meta property="og:locale" content="en_IN">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title)}"><meta name="twitter:description" content="{escape(desc)}"><meta name="twitter:image" content="{SITE["url"]}/assets/img/{og}">
<meta name="keywords" content="shikara ride Alleppey, shikara boat Alappuzha, Alleppey backwater cruise, sunrise cruise Alleppey, sunset cruise Vembanad Lake, Kerala lunch cruise, Rajiv Boat Jetty, kayaking Alleppey">
<meta name="geo.region" content="IN-KL"><meta name="geo.placename" content="Alappuzha, Kerala">
<meta name="author" content="Kalyani Boat Service"><meta name="format-detection" content="telephone=yes">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#FFFDF7">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Yellowtail&display=swap">
<link rel="stylesheet" href="assets/css/style.css?v=34">
<script async src="https://www.googletagmanager.com/gtag/js?id={SITE["ga4"]}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{SITE["ga4"]}",{{allow_google_signals:false,allow_ad_personalization_signals:false}});</script>
{ld}
</head>
<body>
{header(current)}
<main id="main">
{body}
</main>
{footer(path)}
<script src="assets/js/data.js?v=34"></script>
<script src="assets/js/main.js?v=34" defer></script>
{scripts}
</body>
</html>
'''


def chip(t):
    return f'<span class="chip chip--{t["sky"]}">{t["time"]}</span>'


def card(t):
    return f'''<a class="card rv" href="{t["slug"]}.html" data-part="{t["part"]}">
  <div class="card__img">{img(t["img"], sizes="(max-width:700px) 85vw, 380px")}{chip(t)}</div>
  <div class="card__body"><h3>{t["name"]}</h3><p class="mut">{escape(t["lead"])}</p>
    <div class="card__foot"><span><b class="price">{inr(t["price"])}</b> <span class="mut">for two</span></span><span class="go" aria-hidden="true">{ARROW}</span></div></div>
</a>'''


def tours_rail():
    chips = "".join(f'<button type="button" class="filter{" on" if k == "all" else ""}" data-f="{k}">{n}</button>' for k, n in PARTS)
    return f'''<div class="filters" role="group" aria-label="Filter tours by time of day">{chips}</div>
<div class="rail" id="rail">{"".join(card(t) for t in TOURS)}</div>'''


def route_block(t):
    stops = ROUTES[t["route"]]
    extra = [s for s in stops if s not in BASE]
    lis = "".join(f'<li class="{"x" if s in extra else ""}"><span class="n">{i + 1:02d}</span>{escape(s)}</li>' for i, s in enumerate(stops))
    return f'<ol class="route rv">{lis}</ol>'


def extra_label(t):
    return f"₹{t['extra']}" + (f" · ₹{t['extra_food']} with food" if t.get("extra_food") else "")


def price_table():
    rows = "".join(f'<tr><th scope="row"><a href="{t["slug"]}.html">{t["name"]}</a><small>{t["hours"]} hours</small></th><td>{inr(t["price"])}</td><td>{extra_label(t)}</td></tr>' for t in TOURS)
    return f'''<table class="ptable rv"><thead><tr><th scope="col">Tour</th><th scope="col">For two</th><th scope="col">Each extra guest, per hour</th></tr></thead><tbody>{rows}</tbody></table>'''


def faq(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</div>"


def booking(selected="sunrise-cruise", heading="Book your ride"):
    opts = "".join(f'<option value="{t["slug"]}"{" selected" if t["slug"] == selected else ""}>{t["name"]} · {t["time"]}</option>' for t in TOURS)
    opts += '<optgroup label="Kayaking, canoeing &amp; speedboat (rates on request)">' + "".join(f'<option value="{r["slug"]}">{r["name"]} · rates on request</option>' for r in RIDE_OPTIONS) + "</optgroup>"
    t = TOUR[selected]
    return f'''<form class="book rv" data-calc data-email action="enquiry.php" method="post">
  <div class="book__main">
    <h3>{heading}</h3>
    <label class="field"><span>Tour</span><select name="tour">{opts}</select></label>
    <div class="fields">
      <label class="field"><span>Date</span><input type="date" name="date" required></label>
      <div class="field"><span id="g-label">Guests</span>
        <div class="step" role="group" aria-labelledby="g-label"><button type="button" data-step="-1" aria-label="Fewer guests">−</button><output aria-live="polite">2</output><button type="button" data-step="1" aria-label="More guests">+</button></div>
        <input type="hidden" name="guests" value="2"></div>
      <label class="field"><span>Name</span><input name="name" autocomplete="name" required></label>
      <label class="field"><span>Phone / WhatsApp</span><input name="phone" type="tel" autocomplete="tel" required></label>
    </div>
    <label class="field" data-foodfield hidden><span>Extra guests</span><select name="extra_food"><option value="0">Without food · ₹150 per hour</option><option value="1">With food · ₹250 per hour</option></select></label>
    <label class="field"><span>Email (optional)</span><input name="email" type="email" autocomplete="email"></label>
    <label class="field"><span>Start time or a note (optional)</span><input name="message" placeholder="For the Regular Cruise, tell us your start time"></label>
    <label class="hp" aria-hidden="true">Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label>
    <input type="hidden" name="started" value="">
    <p class="status" role="status" hidden></p>
  </div>
  <aside class="book__side">
    <span class="mut">Total</span>
    <span class="sum">{inr(t["price"])}</span>
    <p class="sumnote mut">Price for two guests</p>
    <div class="book__acts"><button type="button" class="btn btn--coral btn--block" data-send="wa">{WA_ICON}<span>Send on WhatsApp</span></button><button type="button" class="btn btn--ghost btn--block" data-send="mail">{MAIL_ICON}<span>Send by email app</span></button><button type="submit" class="btn btn--ghost btn--block">Send by email</button></div>
  </aside>
</form>'''


BUSINESS = {
    "@context": "https://schema.org", "@type": "LocalBusiness", "name": SITE["name"], "url": SITE["url"],
    "image": SITE["url"] + "/assets/img/og-image.jpg", "telephone": SITE["phones"][0], "email": SITE["email"],
    "priceRange": f"{inr(min(t['price'] for t in TOURS))} – {inr(max(t['price'] for t in TOURS))}",
    "address": {"@type": "PostalAddress", "streetAddress": "Near Haveli Backwater Resort, Finishing Point Road, near Rajiv Boat Jetty", "addressLocality": "Alappuzha", "addressRegion": "Kerala", "postalCode": "688013", "addressCountry": "IN"},
    "sameAs": [u for u in (SITE["facebook"], SITE["instagram"], SITE["tripadvisor"], SITE["google_reviews"]) if u],
    "@id": SITE["url"] + "/#business", "foundingDate": str(SITE["since"]), "hasMap": SITE["maps"],
    "description": "Shikara tours, kayaking, canoeing and speedboat rides on the Alleppey backwaters and Vembanad Lake, from Rajiv Boat Jetty.",
    "areaServed": ["Alappuzha", "Alleppey", "Vembanad Lake", "Kuttanad"],
}
PRICE_FAQ = [
    ("Where do we board?", f"All tours start and end at {SITE['jetty']}."),
    ("How is the price calculated?", f"Each price is for two guests. Every extra guest adds {EXTRA_RULE}."),
    ("Can we choose our own time?", f"Yes. The Regular Cruise runs for any three hours you choose, at {inr(TOUR['regular-cruise']['price'])} for two."),
    ("How long is a ride?", f"At least {MIN_HOURS} hours. Every ride starts and ends at Rajiv Boat Jetty."),
    ("How do we book?", "Send us your tour, date and number of guests on WhatsApp, by phone or with the booking form. We confirm availability."),
]

# hero photos, by hour of the day (hour from, hour to, focus)
# temporary AI images (build/hero_ai.py); the client's real photos were: deck-front, shikara-kalyani, guests-seated, shikara-sunset-bow
HERO = [("hero-sunrise", 0, 9.5, "30% 60%"), ("hero-midday", 9.5, 15.5, "30% 60%"), ("hero-sunset", 15.5, 24, "30% 60%")]


STARS = '<span class="stars" aria-hidden="true">★★★★★</span>'


def rating_badge(cls="badge", href="index.html#reviews"):
    """Rating badge for the hero and tour pages; both listings are rated 4.8."""
    return (f'<a class="{cls}" href="{href}" aria-label="Rated {SITE["google_rating"]} out of 5 on Google and {SITE["tripadvisor_rating"]} on Tripadvisor">'
            f'{STARS}<b>{SITE["google_rating"]}</b><span>on Google &amp; Tripadvisor</span></a>')


def reviews():
    cards = ""
    if SITE["google_reviews"]:
        cards += f'''<div class="rev rev--google rv">
  <span class="rev__src">Google</span><span class="rev__score"><b>{SITE["google_rating"]}</b>{STARS}</span>
  <span class="rev__links"><a class="rev__cta" href="{SITE["google_reviews"]}" target="_blank" rel="noopener">Read reviews on Google {ARROW}</a></span></div>'''
    if SITE["tripadvisor"]:
        cards += f'''<div class="rev rev--ta rv">
  <span class="rev__src">Tripadvisor</span><span class="rev__score"><b>{SITE["tripadvisor_rating"]}</b><span class="bubbles" aria-hidden="true">●●●●●</span><span class="mut">{SITE["tripadvisor_reviews"]} reviews</span></span>
  <span class="rev__rank">{escape(SITE["tripadvisor_rank"])}</span>
  <span class="rev__links"><a class="rev__cta" href="{SITE["tripadvisor"]}" target="_blank" rel="noopener">Read reviews on Tripadvisor {ARROW}</a>
  <a class="rev__cta rev__cta--alt" href="{SITE["tripadvisor_write"]}" target="_blank" rel="noopener">Write a review</a></span></div>'''
    if not cards:
        return ""
    return f'''<section class="sec" id="reviews"><div class="wrap">
  <div class="head"><div><h2 class="rv">Loved by guests.</h2><p class="lede rv">Running shikara rides on the Alleppey backwaters since {SITE["since"]}. Read what travellers say, in their own words.</p></div></div>
  <div class="revs">{cards}</div>
</div></section>
'''


# ---------------------------------------------------------------- pages
def home():
    pics = "".join(f'<img src="assets/img/{n}-lg.webp" alt="" data-from="{a}" data-to="{b}" style="object-position:{p}"' + (' class="on" fetchpriority="high"' if i == 0 else ' loading="lazy"') + ">" for i, (n, a, b, p) in enumerate(HERO))
    body = f'''<section class="hero" id="hero" aria-label="Kalyani Boat Service">
  <div class="hero__pics" aria-hidden="true">{pics}</div>
  <div class="hero__wash" aria-hidden="true"></div>
  <div class="wrap hero__inner">
    <div class="hero__text">
      {rating_badge("badge rv", "#reviews")}
      <h1 class="rv">Alleppey <span class="grad grad--hero">by shikara.</span></h1>
      <p class="hero__sub rv">Seven tours from Rajiv Boat Jetty, sunrise to sunset. From {inr(FROM)} for two, {MIN_HOURS} hours.</p>
      <div class="hero__acts rv">{wa(BOOK, "Book on WhatsApp", "btn btn--coral btn--lg")}<a class="btn btn--glass btn--lg" href="#tours"><span>See tours</span>{ARROW}</a></div>
    </div>
    <div class="dial rv">
      <svg class="dial__svg" id="dial" viewBox="0 0 600 320" role="slider" tabindex="0" aria-label="Time of day: drag the sun" aria-valuemin="5" aria-valuemax="19.5" aria-valuenow="6">
        <defs><linearGradient id="pull" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFE7A8"/><stop offset=".6" stop-color="#FFC94A"/><stop offset="1" stop-color="#FFB320"/></linearGradient></defs>
        <line class="dial__hz" x1="10" y1="300" x2="590" y2="300"/>
        <path class="dial__arc" d="M30 300 A270 250 0 0 1 570 300"/>
        <path class="dial__pull" id="dpull" d="M30 300 A270 250 0 0 1 30 300"/>
        <g id="dticks"></g>
        <circle class="dial__halo" id="dhalo" r="24"/><circle class="dial__sun" id="dsun" r="13"/>
      </svg>
      <span class="dial__hint" aria-hidden="true">Drag the sun ⟷</span>
      <div class="dial__read">
        <button type="button" class="dial__play" id="dplay" aria-label="Pause">❚❚</button>
        <a class="dial__now" id="dnow" href="sunrise-cruise.html"><b id="dclock">06:00</b><span id="dname">Sunrise Cruise</span></a>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="tours"><div class="wrap">
  <div class="head"><h2 class="rv">Choose your <span class="grad grad--kayal">time.</span></h2><a class="link" href="tours.html">All tours {ARROW}</a></div>
  {tours_rail()}
</div></section>

{reviews()}
<section class="sec band band--pakal"><div class="wrap split">
  <div class="rv"><h2>Same lake, two moods.</h2><p class="lede">Drag to compare sunrise and sunset on Vembanad Lake.</p>
    <div class="acts"><a class="btn btn--white" href="sunrise-cruise.html"><span>Sunrise · {inr(TOUR['sunrise-cruise']['price'])}</span></a><a class="btn btn--white" href="sunset-cruise.html"><span>Sunset · {inr(TOUR['sunset-cruise']['price'])}</span></a></div></div>
  <div class="compare rv" id="compare">
    {img("kayak-sunrise-group", alt="Sunrise on Vembanad Lake", sizes="(max-width:900px) 100vw, 640px", pos="50% 62%")}
    <div class="compare__top">{img("shikara-sunset-bow", alt="Sunset from a Kalyani shikara", sizes="(max-width:900px) 100vw, 640px")}</div>
    <span class="compare__line" aria-hidden="true"><i></i></span><span class="tag tag--l">Sunrise</span><span class="tag tag--r">Sunset</span>
    <input type="range" min="0" max="100" value="50" aria-label="Compare sunrise and sunset">
  </div>
</div></section>

<section class="sec"><div class="wrap split split--top">
  <div class="sticky rv"><h2>The route.</h2>
    <p class="lede">Every ride is at least {MIN_HOURS} hours, from Rajiv Boat Jetty and back. This is the classic route; other tours take you further.</p>
    <h3 style="margin-top:28px">Places on the way</h3>
    <ul class="places rv">{"".join(f"<li>{escape(s)}</li>" for s in PLACES)}</ul>
    <div class="photo rv">{img("shikara-sunset-bow", sizes="(max-width:900px) 100vw, 560px")}</div></div>
  {route_block(TOUR["sunrise-cruise"])}
</div></section>

<section class="sec band band--soft"><div class="wrap">
  <div class="head"><div><h2 class="rv">On board.</h2><p class="lede rv">Cushioned seating, open sides and a shaded roof. Drinking water and life jackets are on board.</p></div><a class="link" href="gallery.html">Gallery {ARROW}</a></div>
  <div class="bento">
    <figure class="b1 rv">{img("guests-seated", sizes="(max-width:760px) 100vw, 50vw")}</figure>
    <figure class="b2 rv">{img("lunch-banana-leaf", sizes="(max-width:760px) 50vw, 25vw")}</figure>
    <figure class="b3 rv">{img("deck-sofa", sizes="(max-width:760px) 50vw, 25vw")}</figure>
    <figure class="b4 rv">{img("shikara-kalyani", sizes="(max-width:760px) 50vw, 25vw", pos="50% 62%")}</figure>
    <figure class="b5 rv">{img("family-sunset", sizes="(max-width:760px) 50vw, 25vw")}</figure>
  </div>
</div></section>

<section class="sec" id="kayaking"><div class="wrap">
  <div class="kayak rv">
    <div class="kayak__text"><h2>More on the water.</h2><p>Kayaking, canoeing and speedboat rides. Message us for timings and rates.</p>
      <div class="acts">{wa("Hi Kalyani Boat Service! I'd like to know timings and rates for kayaking, canoeing or a speedboat ride.", "Ask for rates", "btn btn--white")}<a class="btn btn--glass" href="kayaking.html"><span>See more</span>{ARROW}</a></div></div>
    <div class="kayak__pics">{img("kayak-sunset-solo", alt="Kayaking", sizes="300px")}{img("canoeing", sizes="300px")}{img("speedboat", sizes="300px")}</div>
  </div>
</div></section>

<section class="sec band band--soft" id="book"><div class="wrap split split--top">
  <div class="rv"><h2>Price for your group.</h2><p class="lede">Each price is for two guests. Extra guests are charged by the hour.</p>{price_table()}{faq(PRICE_FAQ)}</div>
  {booking()}
</div></section>
'''
    return page("index.html", "Kalyani Boat Service | Shikara Tours & Kayaking in Alleppey",
                f"Shikara rides from Rajiv Boat Jetty, Alleppey, from {inr(FROM)} for two: sunrise, lunch, sunset and full-day tours on Vembanad Lake. Kayaking too.",
                body, "index.html", '<script src="assets/js/hero.js?v=34" defer></script>', BUSINESS)


def tours_page():
    rows = "".join(f'''<a class="trow rv" href="{t["slug"]}.html"><span class="trow__img">{img(t["img"], sizes="120px")}</span>
  <span class="trow__main"><b>{t["name"]}</b><span class="mut">{t["time"]} · {t["hours"]} hours · {escape(", ".join(t["includes"]))}</span></span>
  <span class="trow__price"><b>{inr(t["price"])}</b><span class="mut">for two</span></span><span class="go" aria-hidden="true">{ARROW}</span></a>''' for t in TOURS)
    body = f'''<section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Tours</p>
  <h1 class="rv">Shikara tours.</h1><p class="lede rv">Seven tours from Rajiv Boat Jetty. Prices are for two guests.</p></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="trows">{rows}</div></div></section>
<section class="sec band band--soft" id="book"><div class="wrap split split--top">
  <div class="rv"><h2>Price for your group.</h2><p class="lede">Each price is for two guests. Extra guests are charged by the hour.</p>{price_table()}{faq(PRICE_FAQ)}</div>
  {booking()}
</div></section>'''
    schema = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f'{SITE["url"]}/{t["slug"]}.html', "name": t["name"]} for i, t in enumerate(TOURS)]}
    return page("tours.html", "Shikara Tours, Timings & Prices | Kalyani Boat Service, Alleppey",
                f"Shikara tours from Rajiv Boat Jetty, Alleppey: timings and prices for two, from {inr(FROM)}. Sunrise, breakfast, lunch, sunset, half-day and full-day.",
                body, "tours.html", schema=schema)


def tour_page(t):
    other = [o for o in TOURS if o is not t][:3]
    inc = "".join(f"<li>{escape(i)}</li>" for i in t["includes"])
    extra = [s for s in ROUTES[t["route"]] if s not in BASE]
    route_note = "Highlighted stops are added on this tour." if extra else "The classic route, from Rajiv Boat Jetty and back."
    qas = [
        ("Where do we board?", f"At {SITE['jetty']}. The tour ends there too."),
        ("How much for more than two guests?", f"{inr(t['price'])} covers two guests. Each extra guest adds ₹{t['extra']} per hour without food, which is {inr(t['extra'] * t['hours'])} per person on this {t['hours']}-hour tour." + (f" With food it is ₹{t['extra_food']} per hour, which is {inr(t['extra_food'] * t['hours'])} per person." if t.get("extra_food") else "")),
        ("How do we book?", "Send us your date and number of guests on WhatsApp, by phone or with the form below. We confirm availability."),
    ]
    body = f'''<section class="thero"><div class="wrap thero__grid">
  <div class="thero__text"><p class="crumbs"><a href="index.html">Home</a> / <a href="tours.html">Tours</a> / {t["name"]}</p>{chip(t)}
    <h1 class="rv">{t["name"]}</h1><p class="lede rv">{escape(t["lead"])}</p>
    <div class="facts rv"><div><span class="mut">Time</span><b>{t["time"]}</b></div><div><span class="mut">Duration</span><b>{t["hours"]} hours</b></div><div><span class="mut">Price for two</span><b class="price">{inr(t["price"])}</b></div><div><span class="mut">Extra guest / hour</span><b>{extra_label(t)}</b></div></div>
    {rating_badge("badge badge--light rv")}
    <div class="acts rv">{wa(f"Hi Kalyani Boat Service! I'd like to book the {t['name']} ({t['time']}).", "Book on WhatsApp", "btn btn--coral btn--lg")}<a class="btn btn--ghost btn--lg" href="#book"><span>Price for your group</span></a></div></div>
  <div class="thero__img rv">{img(t["img"], sizes="(max-width:900px) 100vw, 640px", eager=True)}</div>
</div></section>

<section class="sec"><div class="wrap split split--top">
  <div class="rv"><h2>What's included.</h2>
    <div class="incl rv"><h3>Included</h3><ul class="ticks">{inc}</ul>
      <h3>On board</h3><ul class="ticks"><li>Cushioned seating, open sides and a shaded roof</li><li>Drinking water and life jackets</li></ul></div>
    <div class="photo rv">{img("guests-seated" if t["img"] != "guests-seated" else "deck-sofa", sizes="(max-width:900px) 100vw, 560px")}</div></div>
  <div><h2 class="rv">The route.</h2><p class="lede rv">{route_note}</p>{route_block(t)}</div>
</div></section>

<section class="sec band band--soft" id="book"><div class="wrap split split--top">
  <div class="rv"><h2>Book this tour.</h2>{faq(qas)}</div>
  {booking(t["slug"])}
</div></section>

<section class="sec"><div class="wrap">
  <div class="head"><h2 class="rv">More tours.</h2><a class="link" href="tours.html">All tours {ARROW}</a></div>
  <div class="rail">{"".join(card(o) for o in other)}</div>
</div></section>'''
    schema = [
        {"@context": "https://schema.org", "@type": "TouristTrip", "name": t["name"], "description": t["lead"], "touristType": "Backwater cruise",
         "provider": {"@type": "LocalBusiness", "name": SITE["name"], "telephone": SITE["phones"][0]},
         "itinerary": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s} for i, s in enumerate(ROUTES[t["route"]])]},
         "offers": {"@type": "Offer", "price": t["price"], "priceCurrency": "INR", "description": "Price for two guests", "url": f'{SITE["url"]}/{t["slug"]}.html'}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]},
    ]
    return page(f'{t["slug"]}.html', f'{t["title"]} | {inr(t["price"])} for two | Kalyani',
                f'{t["name"]} from Rajiv Boat Jetty, Alleppey: {t["time"]}, {t["hours"]} hours, {inr(t["price"])} for two. {", ".join(t["includes"])}.',
                body, "tours.html", schema=schema)


RIDE_OPTIONS = [{"slug": "kayaking", "name": "Kayaking"}, {"slug": "canoeing", "name": "Canoeing"}, {"slug": "speedboat", "name": "Speedboat"}]
RIDES = [
    ("Kayaking", "kayak-sunset-group", "Paddle through narrow canals lined with coconut palms and see village life up close."),
    ("Canoeing", "canoeing", "Traditional wooden canoes glide quietly through the backwaters, away from motorboats."),
    ("Speedboat", "speedboat", "A fast ride across the backwaters, with experienced operators at the helm."),
]


def kayaking():
    rides = "".join(f'''<article class="ride rv"><div class="ride__img">{img(p, sizes="(max-width:760px) 100vw, 420px")}</div><div class="ride__body"><h3>{n}</h3><p class="mut">{d}</p>{wa(f"Hi Kalyani Boat Service! I'd like to know {n.lower()} timings and rates.", "Ask for rates", "btn btn--ghost btn--sm")}</div></article>''' for n, p, d in RIDES)
    photos = "".join(f'<figure class="rv">{img(n, sizes="(max-width:700px) 100vw, 420px")}</figure>' for n in ["kayak-trees", "kayak-sunset-solo", "kayak-rainbow", "kayak-canal", "kayak-sunrise-group"])
    body = f'''<section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Kayaking &amp; more</p>
  <h1 class="rv">More on the water.</h1><p class="lede rv">Kayaking, canoeing and speedboat rides. Message us for timings and rates.</p></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="rides">{rides}</div></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="masonry">{photos}</div></div></section>'''
    return page("kayaking.html", "Kayaking, Canoeing & Speedboat in Alleppey | Kalyani Boat Service",
                "Kayaking, canoeing and speedboat rides on the Alleppey backwaters with Kalyani Boat Service. Message us on WhatsApp for timings and rates.", body, "kayaking.html", schema=BUSINESS)


def gallery():
    order = ["shikara-sunset-bow", "guests-seated", "kayak-sunset-group", "lunch-banana-leaf", "group-bow", "canoeing", "family-sunset", "shikara-kalyani",
             "speedboat", "kayak-trees", "deck-sofa", "guests-bow", "kayak-rainbow", "shikara-jetty-wide", "seating-interior", "chairs-green", "deck-front", "kayak-sunset-solo", "deck-yellow", "chairs-pink"]
    kind = lambda n: "water" if n.startswith(("kayak", "canoe", "speed")) else "guests" if n.startswith(("guests", "group", "family", "lunch")) else "boat"
    figs = "".join(f'<figure class="rv" data-part="{kind(n)}">{img(n, sizes="(max-width:700px) 100vw, 420px")}<figcaption>{escape(CAPTIONS[n])}</figcaption></figure>' for n in order)
    chips = "".join(f'<button type="button" class="filter{" on" if k == "all" else ""}" data-f="{k}">{l}</button>' for k, l in (("all", "All"), ("boat", "The shikara"), ("guests", "Guests & food"), ("water", "Kayaking & more")))
    body = f'''<section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Gallery</p>
  <h1 class="rv">Gallery.</h1></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="filters" role="group" aria-label="Filter photos">{chips}</div><div class="masonry">{figs}</div></div></section>'''
    return page("gallery.html", "Gallery | Kalyani Boat Service, Alleppey", "Photos of shikara rides, Kerala lunch, sunsets and kayaking with Kalyani Boat Service on the Alleppey backwaters.", body, "gallery.html")


def contact():
    phones = "".join(f'<a class="cline" href="tel:{p.replace(" ", "")}"><span class="mut">Phone / WhatsApp</span><b>{p}</b></a>' for p in SITE["phones"])
    body = f'''<section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / Contact</p>
  <h1 class="rv">Get in touch.</h1></div></section>
<section class="sec" style="padding-top:0"><div class="wrap split split--top">
  <div class="clines rv">{phones}<a class="cline" href="mailto:{SITE["email"]}"><span class="mut">Email</span><b>{SITE["email"]}</b></a><a class="cline" href="{SITE["maps"]}" target="_blank" rel="noopener"><span class="mut">Find us</span><b>{SITE["address"]}</b></a><div class="cline"><span class="mut">Follow us</span><b><a href="{SITE["instagram"]}" target="_blank" rel="noopener">Instagram</a> · <a href="{SITE["facebook"]}" target="_blank" rel="noopener">Facebook</a></b></div></div>
  {booking(heading="Send a booking request")}
</div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="mapbox rv" data-map="https://www.google.com/maps?q=Kalyani+Boat+Service,+Finishing+Point+Road,+Alappuzha&output=embed">
  <div class="mapbox__cover"><b>Rajiv Boat Jetty, Alappuzha</b><span class="mut">{escape(SITE["address"])}</span>
  <div class="acts" style="margin-top:14px"><button type="button" class="btn btn--coral" data-showmap>Show map</button><a class="btn btn--ghost" href="{SITE["maps"]}" target="_blank" rel="noopener"><span>Open in Google Maps</span></a></div>
  <p class="mut" style="font-size:13px;margin-top:10px">The map is loaded from Google when you tap Show map.</p></div></div></div></section>'''
    return page("contact.html", "Contact & Book | Kalyani Boat Service, Alleppey",
                "Book a shikara tour in Alleppey. Call or WhatsApp +91 98473 86262 or +91 97477 98412, or send an enquiry. Rajiv Boat Jetty, Alappuzha.", body, "contact.html", schema=BUSINESS)


def simple(path, title, desc, h1, html, noindex=False, base=False):
    body = f'''<section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / {h1}</p><h1>{h1}</h1></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="prose">{html}</div></div></section>'''
    return page(path, title, desc, body, noindex=noindex, base=base)


TERMS = f'''<h2>Prices</h2><ul><li>Each tour price is for two guests.</li><li>Each extra guest is charged {EXTRA_RULE}.</li><li>Every ride is at least {MIN_HOURS} hours.</li><li>Prices are in Indian Rupees.</li></ul>
<h2>Booking</h2><ul><li>A booking is confirmed when we confirm it to you on WhatsApp or by phone.</li><li>Payment and cancellation terms are shared when we confirm your booking.</li></ul>
<h2>Boarding</h2><ul><li>All tours start and end at {SITE["jetty"]}.</li></ul>
<p>Questions? Call {SITE["phones"][0]} or message us on WhatsApp.</p>'''

PRIVACY = f'''<h2>What we receive</h2><p>When you send a booking request we receive your name, phone number, optional email, tour, date, number of guests and any note you add.</p>
<h2>How we use it</h2><p>Only to reply to you and arrange your booking. Requests sent by email arrive at {SITE["email"]}. Messages sent on WhatsApp are handled by WhatsApp.</p>
<h2>Visitor statistics and cookies</h2><p>We use Google Analytics to understand how visitors use this website: for example, how many people visit, which pages they open, and whether they tap the WhatsApp, call or booking buttons. Google Analytics sets cookies and receives information such as your approximate location, device and browser. We have turned off Google's advertising features (Google signals and ad personalisation) for this website, we do not run ads, and we do not send your name, phone number or booking details to Google Analytics. You can block these cookies in your browser settings, or with Google's opt-out add-on at tools.google.com/dlpage/gaoptout. Google's privacy policy applies to the data Google receives.</p><p>The map on the Contact page loads from Google only when you tap Show map.</p>'''


def apple_icon(path):
    """Home-screen icon for phones: coral gradient, pale sun and the shikara hull, matching favicon.svg."""
    from PIL import ImageDraw
    n = 180
    im = Image.new("RGB", (n, n))
    top, bot = (214, 62, 26), (255, 138, 107)
    for y in range(n):
        k = y / (n - 1)
        ImageDraw.Draw(im).line([(0, y), (n, y)], fill=tuple(round(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    d = ImageDraw.Draw(im)
    d.ellipse([62, 46, 118, 102], fill=(255, 226, 216))
    s = n / 64
    hull = [(10, 44), (48, 44), (54, 40), (56, 34), (59, 36), (58, 41), (54, 48), (46, 53), (18, 53), (12, 50)]
    d.polygon([(x * s, y * s) for x, y in hull], fill=(22, 32, 29))
    im.save(path)


def build():
    for old in ["hours.html", "the-boat.html", "kayak.html", "book.html", "shikara-tours.html", "about.html"]:
        (OUT / old).unlink(missing_ok=True)
    pages = {
        "index.html": home(), "tours.html": tours_page(), "kayaking.html": kayaking(), "gallery.html": gallery(), "contact.html": contact(),
        "terms.html": simple("terms.html", "Booking Terms | Kalyani Boat Service", "Booking terms for Kalyani Boat Service, Alleppey.", "Booking terms", TERMS),
        "privacy.html": simple("privacy.html", "Privacy | Kalyani Boat Service", "How Kalyani Boat Service handles booking details.", "Privacy", PRIVACY),
        "thank-you.html": simple("thank-you.html", "Request sent | Kalyani Boat Service", "Your booking request has been sent.", "Request sent",
                                 f'<p class="lede">We received your booking request and will confirm on WhatsApp or by phone.</p><div class="acts">{wa("Hi Kalyani Boat Service! I just sent a booking request on your website.", "Message us on WhatsApp")}<a class="btn btn--ghost" href="index.html"><span>Back to home</span></a></div>', noindex=True),
        "404.html": simple("404.html", "Page not found | Kalyani Boat Service", "This page could not be found.", "Page not found",
                           '<p class="lede">This page does not exist.</p><div class="acts"><a class="btn btn--coral" href="tours.html"><span>See tours</span></a><a class="btn btn--ghost" href="index.html"><span>Home</span></a></div>', noindex=True, base=True),
    }
    for t in TOURS:
        pages[f'{t["slug"]}.html'] = tour_page(t)
    apple_icon(OUT / "apple-touch-icon.png")
    for name, html in pages.items():
        (OUT / name).write_text(html, encoding="utf-8")

    data = {"whatsapp": SITE["whatsapp"], "email": SITE["email"], "tours": [{k: t.get(k) for k in ("slug", "name", "start", "end", "hours", "price", "extra", "extra_food", "time")} for t in TOURS],
            "rides": RIDE_OPTIONS}
    (OUT / "assets/js/data.js").write_text("/* generated by build/build.py */\nwindow.KALYANI=" + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")
    (OUT / "assets/js/tours.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    urls = [p for p in pages if p not in ("404.html", "thank-you.html")]
    sm = "".join(f'<url><loc>{SITE["url"]}/{"" if p == "index.html" else p}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>' for p in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /enquiry.php\nSitemap: {SITE['url']}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {len(pages)} pages into {OUT}")


if __name__ == "__main__":
    build()
