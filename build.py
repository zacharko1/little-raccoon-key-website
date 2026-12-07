#!/usr/bin/env python3
"""Little Raccoon Key site builder.

Every page is assembled from the shared components below (head, header, footer,
photo, closing invitation) plus that page's own content. Edit copy here, run
`python3 build.py`, and the finished site is written to ./dist.
No frameworks, no subscriptions: the output is plain HTML, CSS and JS.
"""
import json, os, shutil, html, re, sys, math
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
# Build modes: preview (relative .html links, noindex, for review links)
#              staging (clean URLs, noindex, for a password-free staging site)
#              production (clean URLs, indexable)
MODE = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('--mode=')), 'production')
DIST = os.path.join(ROOT, {'production': 'dist', 'staging': 'dist-staging', 'preview': 'dist-preview'}[MODE])
if '--vercel' in sys.argv:
    # Vercel: production deployments build the indexable site; preview deployments build the noindex staging site. Both write to dist/.
    MODE = 'production' if os.environ.get('VERCEL_ENV') == 'production' else 'staging'
    DIST = os.path.join(ROOT, 'dist')
SET = json.load(open(os.path.join(ROOT, 'content/settings.json')))
MAP = json.load(open(os.path.join(ROOT, 'content/map.json')))
SITE = 'https://littleraccoonkey.com'
META = json.load(open(os.path.join(ROOT, 'assets/photos/meta.json')))
E = html.escape

CONTACT = dict(
    email='hello@littleraccoonkey.com', phone='(512) 200-3124', tel='+15122003124',
    street='1 Harbor Rd, Suite 1', city='Jekyll Island', region='GA', zip='31527',
    instagram='https://www.instagram.com/littleraccoonkey', facebook='https://www.facebook.com/littleraccoonkey')

NAV = [('index.html', 'Home', '/'), ('the-island.html', 'The Island', '/the-island'),
       ('experiences.html', 'Experiences', '/experiences'), ('private-events.html', 'Private Events', '/private-events'),
       ('partnerships.html', 'Partnerships', '/partnerships'), ('gallery.html', 'Gallery', '/gallery')]

# ---------------------------------------------------------------- components

def photo(slug, alt, sizes='100vw', eager=False, cls='ph', ratio=''):
    m = META[slug]
    w = min(1600, m['w']); h = round(m['h'] * w / m['w'])
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<div class="{cls} {ratio}"><img src="assets/photos/{slug}-1600.webp" '
            f'srcset="assets/photos/{slug}-800.webp 800w, assets/photos/{slug}-1600.webp {w}w" sizes="{sizes}" '
            f'width="{w}" height="{h}" {load} decoding="async" alt="{E(alt)}"></div>')

def head(p):
    url = SITE + p['path']
    og = f"{SITE}/assets/photos/{p['og']}-1600.webp"
    ld = json.dumps(p['ld'], ensure_ascii=False, indent=1).replace('</', '<\\/')
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p['title'])}</title>
<meta name="description" content="{E(p['desc'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Little Raccoon Key">
<meta property="og:title" content="{E(p['title'])}">
<meta property="og:description" content="{E(p['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F9F7F2">
<meta name="color-scheme" content="light">
{'' if MODE == 'production' else '<meta name="robots" content="noindex, nofollow">'}
<link rel="icon" type="image/png" href="assets/img/favicon.png">
<link rel="preload" href="assets/fonts/ibarra-real-nova-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/jost-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
{p.get('preload','')}
<script type="application/ld+json">{ld}</script>
</head>
<body class="{p.get('bodyclass','')}" data-page="{p['key']}">
<a class="skip" href="#main">Skip to content</a>
'''

def header(active):
    links = ''.join(f'<a href="{f}"{" aria-current=\"page\"" if f == active else ""}>{n}</a>' for f, n, _ in NAV)
    dlinks = ''.join(f'<a href="{f}"{" aria-current=\"page\"" if f == active else ""}>{n}</a>' for f, n, _ in NAV) + '<a href="inquire.html">Inquire</a>'
    return f'''<header class="hdr">
 <div class="wrap">
  <a class="brand" href="index.html" aria-label="Little Raccoon Key, home"><img class="d" src="assets/img/logo-dark.png" width="518" height="109" alt="Little Raccoon Key"></a>
  <a class="btn btn-gold" href="inquire.html" data-cta="header-inquire"{" aria-current=\"page\"" if active=="inquire.html" else ""}>Inquire</a>
  <button class="menu-btn" aria-expanded="false" aria-controls="drawer" aria-label="Open menu"><span class="menu-word">Menu</span><span class="bars"><span></span><span></span></span></button>
 </div>
</header>
<div class="drawer" id="drawer" aria-hidden="true">
 <div class="drawer-top"><img src="assets/img/logo-light.png" width="518" height="109" alt="Little Raccoon Key"><button class="drawer-close" aria-label="Close menu">&times;</button></div>
 <nav aria-label="Mobile">{dlinks}</nav>
 <a class="btn btn-gold" href="inquire.html" data-cta="drawer-inquire">Plan Your Experience</a>
 <p class="small">A private island in Georgia&rsquo;s Golden Isles<br>{CONTACT['email']}</p>
</div>
'''

def footer():
    y = date.today().year
    return f'''<footer class="ftr">
 <div class="wrap">
  <div class="grid">
   <div class="c1">
    <img class="logo" src="assets/img/logo-light.png" width="518" height="109" alt="Little Raccoon Key" loading="lazy">
    <p>A private island in Georgia&rsquo;s Golden Isles, about ten minutes by water from Jekyll Island. Every visit is arranged personally, by inquiry.</p>
    <p><a class="btn btn-gold" href="inquire.html" data-cta="footer-plan">Plan Your Experience</a></p>
   </div>
   <div class="c2"><h3 class="fh">Contact</h3><ul>
    <li><a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a></li>
    <li><a href="tel:{CONTACT['tel']}">{CONTACT['phone']}</a></li>
    <li>{CONTACT['street']}<br>{CONTACT['city']}, {CONTACT['region']} {CONTACT['zip']}</li>
   </ul></div>
   <div class="c3"><h3 class="fh">Explore</h3><ul>{''.join(f'<li><a href="{f}">{n}</a></li>' for f,n,_ in NAV[1:])}<li><a href="inquire.html">Inquire</a></li></ul></div>
   <div class="c4"><h3 class="fh">Follow the island</h3><ul>
    <li><a href="{CONTACT['instagram']}" rel="noopener">Instagram, @littleraccoonkey</a></li>
    <li><a href="{CONTACT['facebook']}" rel="noopener">Facebook</a></li>
   </ul>
   <h3 class="fh" style="margin-top:28px">Operating partners</h3><ul><li>Anchor Excursions</li><li>Turtle Tides</li></ul></div>
  </div>
  <div class="base"><span>&copy; {y} Little Raccoon Key. All rights reserved.</span>{legal_links()}<span>Daytime experiences by private inquiry. No overnight stays.</span></div>
 </div>
</footer>
<script src="assets/config.js"></script>
<script src="assets/site.js" defer></script>
</body>
</html>
'''

def legal_links():
    out = []
    if SET['legal']['privacy_policy_approved']: out.append('<a href="privacy.html">Privacy</a>')
    if SET['legal']['booking_terms_approved']: out.append('<a href="terms.html">Booking terms</a>')
    return f'<span class="legal">{" ".join(out)}</span>' if out else ''

def pct(lat, lon):
    W0, S0, E0, N0 = MAP['bbox']
    return ((lon - W0) / (E0 - W0) * 100, (N0 - lat) / (N0 - S0) * 100)

def region_map():
    """Regional map. The island and departure markers appear only once their coordinates are verified in settings."""
    labels = {'Brunswick': ('Brunswick', 'town', 'r'), 'St. Simons Island': ('St. Simons Island', 'isle', 'r'), 'Sea Island': ('Sea Island', 'isle', 'r'),
              'Jekyll Island': ('Jekyll Island', 'isle', 'r'), 'Sidney Lanier Bridge': ('Sidney Lanier Bridge', 'mark', 'l')}
    pins = ''
    for key, (name, kind, side) in labels.items():
        x, y = pct(*MAP['places'][key])
        pins += f'<span class="pin {kind} {side}" style="left:{x:.2f}%;top:{y:.2f}%"><i></i>{name}</span>'
    x, y = pct(31.04, -81.30); pins += f'<span class="sea" style="left:{x:.1f}%;top:{y:.1f}%">Atlantic Ocean</span>'
    x, y = pct(31.118, -81.405); pins += f'<span class="sea sm" style="left:{x:.1f}%;top:{y:.1f}%">St. Simons Sound</span>'
    isl, dep = SET['island_location'], SET['departure_point']
    route = ''
    if isl['verified'] and isl['lat'] is not None:
        x, y = pct(isl['lat'], isl['lon'])
        pins += f'<span class="pin key r" style="left:{x:.2f}%;top:{y:.2f}%"><i></i>Little Raccoon Key</span>'
        if dep['verified'] and dep['lat'] is not None:
            x2, y2 = pct(dep['lat'], dep['lon'])
            pins += f'<span class="pin dep l" style="left:{x2:.2f}%;top:{y2:.2f}%"><i></i>{E(dep["name"])}</span>'
            vw, vh = MAP['vw'], MAP['vh']
            route = (f'<svg class="route" viewBox="0 0 {vw} {vh}" preserveAspectRatio="none" aria-hidden="true"><path d="M{x2*vw/100:.1f} {y2*vh/100:.1f} L{x*vw/100:.1f} {y*vh/100:.1f}" '
                     f'fill="none" stroke="#35454B" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')
    note = ''
    if not isl['verified'] and MODE == 'preview':
        note = '<p class="draft-note">Draft for owner review: the Little Raccoon Key marker and departure route appear once the island’s coordinates are confirmed. They are not shown on the live site until then.</p>'
    return f'''<figure class="map" aria-label="Map of the Golden Isles showing Brunswick, St. Simons Island, Sea Island and Jekyll Island">
 <div class="map-frame" style="aspect-ratio:{MAP['vw']}/{MAP['vh']}"><img src="assets/img/golden-isles-map.svg" width="{MAP['vw']}" height="{MAP['vh']}" alt="" loading="lazy" decoding="async">{route}{pins}</div>
 <figcaption>The Golden Isles of Georgia. Map data: U.S. Census Bureau TIGER; place positions &copy; OpenStreetMap contributors.</figcaption>
 {note}
</figure>'''

def testimonials_block():
    items = [t for t in SET['testimonials'] if t.get('approved')]
    if not items: return ''
    q = ''.join(f'<blockquote><p>{E(t["quote"])}</p><footer>{E(t["name"])}{", " + E(t["context"]) if t.get("context") else ""}</footer></blockquote>' for t in items)
    return f'<section class="band tight" aria-labelledby="tst-h"><div class="wrap"><span class="kicker">In our guests’ words</span><h2 id="tst-h" class="sr">Guest testimonials</h2><div class="quotes">{q}</div></div></section>'

def case_studies_block():
    items = [c for c in SET['case_studies'] if c.get('approved')]
    if not items: return ''
    cards = ''
    for c in items:
        ph = photo(c['photo'], c['title'], '(max-width:860px) 100vw, 33vw', ratio='r-32') if c.get('photo') in META else ''
        meta = ' · '.join(x for x in [c.get('client', ''), c.get('date', ''), (c.get('guests', '') + ' guests') if c.get('guests') else ''] if x)
        cards += f'<article class="case">{ph}<h3>{E(c["title"])}</h3><p class="small muted">{E(meta)}</p><p>{E(c["summary"])}</p></article>'
    return f'<section class="band" aria-labelledby="cs-h"><div class="wrap"><span class="kicker">Recent gatherings</span><h2 id="cs-h">Days we have hosted</h2><div class="cases">{cards}</div></div></section>'

def press_block():
    items = [p for p in SET['press'] if p.get('approved') and p.get('url')]
    if not items: return ''
    li = ''.join(f'<li><a href="{E(p["url"])}" rel="noopener">{E(p["outlet"])}</a><span>{E(p["title"])}{", " + str(p["year"]) if p.get("year") else ""}</span></li>' for p in items)
    return f'<section class="band tight" aria-labelledby="pr-h"><div class="wrap"><span class="kicker">In the press</span><h2 id="pr-h" class="sr">Press coverage</h2><ul class="press">{li}</ul></div></section>'

def brochure_btn(key, label, cta):
    f = SET['brochures'].get(key)
    if not f or not os.path.exists(os.path.join(ROOT, 'assets/docs', f)): return ''
    return f'<a class="btn btn-line" href="assets/docs/{E(f)}" download data-cta="{cta}" data-brochure="{key}">{label}</a>'

def closing(slug, alt, line="Let&rsquo;s create something extraordinary.", btn="Plan Your Experience", href="inquire.html", cta="closing"):
    return f'''<section class="closing" aria-labelledby="closing-h">
 {photo(slug, alt, eager=False)}
 <div><h2 id="closing-h">{line}</h2>
 <div class="btn-row"><a class="btn btn-gold" href="{href}" data-cta="{cta}">{btn}</a></div></div>
</section>
'''

def phero(slug, alt, kicker, h1, sub, pos='50% 50%', btns=''):
    row = f'<div class="btn-row">{btns}</div>' if btns else ''
    return f'''<section class="phero">
 {photo(slug, alt, eager=True).replace('<img ', f'<img style="object-position:{pos}" ')}
 <div class="wrap"><span class="kicker">{kicker}</span><h1>{h1}</h1><p>{sub}</p>{row}</div>
</section>
'''

def table_strip(kicker='From the island table', title='Cooked over live fire, served on the shore.'):
    return f'''<section class="band tight" aria-labelledby="table-h"><div class="wrap">
 <div class="sec-head"><div><span class="kicker">{kicker}</span><h2 id="table-h">{title}</h2></div><a class="textlink" href="experiences.html#private-chef">Private chef experiences</a></div>
 <div class="strip">
  {photo('chef-cooking-over-open-fire','A chef cooking over the open-fire grill on the island','(max-width:700px) 50vw, 25vw', ratio='r-34')}
  {photo('skewers-over-the-fire','Skewers of vegetables and meat roasting over the island fire pit','(max-width:700px) 50vw, 25vw', ratio='r-34')}
  {photo('chef-board-on-striped-linen','A chef’s board of grilled bread and sausage on striped linen','(max-width:700px) 50vw, 25vw', ratio='r-34')}
  {photo('island-table-service','A chef serving grilled vegetables at a table set outdoors','(max-width:700px) 50vw, 25vw', ratio='r-34')}
 </div>
</div></section>
'''

ORG = {"@type": ["TouristAttraction", "LocalBusiness"], "@id": SITE + "/#lrk", "name": "Little Raccoon Key",
       "description": "A private island in Georgia's Golden Isles offering curated island experiences, private events and coastal gatherings by inquiry.",
       "url": SITE + "/", "email": CONTACT['email'], "telephone": "+1-512-200-3124",
       "image": SITE + "/assets/photos/island-across-calm-water-1600.webp", "logo": SITE + "/assets/img/logo-dark.png",
       "address": {"@type": "PostalAddress", "streetAddress": CONTACT['street'], "addressLocality": "Jekyll Island", "addressRegion": "GA", "postalCode": "31527", "addressCountry": "US"},
       "areaServed": ["Jekyll Island", "St. Simons Island", "Sea Island", "Brunswick", "Golden Isles of Georgia"],
       "isAccessibleForFree": False, "publicAccess": False,
       "sameAs": [CONTACT['instagram'], CONTACT['facebook']]}

def crumbs(name, path):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": SITE + path}]}

def graph(*items): return {"@context": "https://schema.org", "@graph": [ORG, *items]}

# ---------------------------------------------------------------- experiences data

XP = [
 dict(slug='private-island-days', name='Private island day trips', photo='guests-walking-the-island', alt='Two guests walking the shell beach of Little Raccoon Key under summer clouds',
      body='Cross the sound by boat, step onto your own stretch of shoreline and let the day unfold. Walk the oyster dunes, learn to read the traces of the island’s earliest people, swim, read in the shade, or simply sit with the view across to Jekyll and St. Simons.',
      inc='Boat crossing with marine history and biology along the way, an island walk on the oyster dunes, an ancient oyster reef lesson, and the story of the island from its earliest inhabitants onward.'),
 dict(slug='sunset-experiences', name='Sunset experiences', photo='marsh-sunset-golden-isles', alt='The sun setting over the salt marsh and St. Simons Sound from Little Raccoon Key',
      body='The light on the Golden Isles turns gold and then rose in the last hour of the day, and the island faces it directly. Arrive in the late afternoon for a toast on the shell beach, a chef-prepared spread, and a boat ride home under the first stars.',
      inc='Late-afternoon crossing, a curated sunset setting on the shore, food and drink planned around your group.'),
 dict(slug='oyster-reef-roasts', name='Oyster reef roasts', photo='ancient-oyster-shells-in-hand', alt='A guest holding oyster shells gathered from the island’s ancient reef',
      body='The island itself is built on oysters, so there is no better place to roast them. A Georgia coast tradition served where it belongs: oysters roasted over open fire, shucking lessons for anyone who wants one, and a living reef a few steps away.',
      inc='Chef-prepared oysters and sides, beverages, shucking lessons, an ancient reef lesson and the island’s history, with the boat crossing both ways.'),
 dict(slug='low-country-boils', name='Low Country boils', photo='grilled-coastal-fare', alt='Fire-cooked sausage, steak and vegetables on an open grill on the island',
      body='Local white shrimp, sausage, corn and potatoes poured out across the table, the way coastal Georgia has always gathered. Unhurried, generous and made for groups who like to linger.',
      inc='A chef-prepared boil with all food, beverages, plates and service, shrimp-peeling lessons, and the island tour and crossing.'),
 dict(slug='private-chef', name='Private chef experiences', photo='chef-cooking-over-open-fire', alt='A chef cooking over the open-fire grill on Little Raccoon Key',
      body='A chef cooks on the island for your group alone, over live fire and with the coast’s best ingredients: blue crab, local shrimp, Georgia-grown produce and olive oil, the day’s catch. Menus are written around your guests, from a long, relaxed lunch to a plated table on the sand.',
      inc='Menu planning with the chef, on-island cooking and service, dietary needs discussed during planning.'),
 dict(slug='fishing', name='Fishing excursions', photo='fishing-from-the-marsh-edge', alt='A guest fishing from the marsh edge on Little Raccoon Key',
      body='Captain-guided fishing in the sounds and creeks around the island, with time to cast a net from the shore and learn what lives in these waters. Suited to first-timers and seasoned anglers alike.',
      inc='Boat time to the captain’s chosen spots, assisted fishing and cast-netting, a short history of the island.'),
 dict(slug='history-ecology', name='Historical and ecological tours', photo='oyster-shell-dunes', alt='Dunes of ancient oyster shell along the island’s shoreline',
      body='Little Raccoon Key holds centuries of coastal history: shell middens and mounds left by Native people who harvested these waters, and the traces of French, Spanish and English exploration. A guided walk reads the island like a book, from its ancient reef to the present day. Everything we find stays where the tide left it.',
      inc='Guided island walk on the oyster dunes, the island’s story from its earliest inhabitants through European exploration, and marine biology on the water.'),
 dict(slug='bird-watching', name='Bird watching', photo='driftwood-over-the-marsh', alt='A weathered driftwood branch arching over the spartina marsh',
      body='The Georgia coast lies on the Atlantic Flyway, and migratory shorebirds pass through the marsh with the seasons. Pelicans dive in the sound, wading birds work the reef at low tide, and the quiet of an uninhabited island makes it easy to watch them.',
      inc='Time on the marsh edge and shoreline at the best tide, with guidance on what to look for.'),
 dict(slug='wildlife', name='Wildlife exploration', photo='young-explorer-wading', alt='A young guest wading into the shallows with a net',
      body='Dolphins often travel the channel between Jekyll and the island, and the shallows are full of life: blue crabs, fiddler crabs, dozens of species of fish. Wade in with a net, turn over a shell, and let the youngest explorers lead the way.',
      inc='Marine biology during the crossing, shoreline and shallows exploration, nets and guidance.'),
 dict(slug='wellness', name='Wellness experiences', photo='marsh-at-first-light', alt='Early light over tide pools in the salt marsh',
      body='An island with no one else on it is its own kind of restoration. Mornings on the water with Turtle Tides, slow walks through the spartina, time to breathe and be unreachable. Wellness days are shaped around your group, from a quiet morning to a full retreat.',
      inc='Arranged on request: guided paddling, nature walks, restorative time on the shore, a healthful menu.'),
 dict(slug='group-outings', name='Customized group outings', photo='family-discovery', alt='A father carrying his child on his shoulders across the island’s marsh',
      body='Families, clubs, teams and friends who want something no one else can book. Tell us who is coming and what they love, and we will combine the island, the water and the table into a day designed for them.',
      inc='Any combination of the experiences above, with transportation, food and timing coordinated for your group.'),
]

EVENTS = [
 ('corporate', 'Corporate retreats and team outings', 'Take the team somewhere no one has been. Strategy in the morning, the island in the afternoon, a fire-cooked meal before the crossing home.'),
 ('clubs', 'Country club and yacht club events', 'A member outing unlike any other on the calendar, with transportation from the marina, hosted time on the island and a menu worthy of the occasion.'),
 ('celebrations', 'Private celebrations and birthdays', 'Milestone birthdays, anniversaries and reunions on an island that is yours for the day.'),
 ('wedding-weekends', 'Wedding weekend gatherings', 'A welcome party, a farewell gathering or a day of island time for the wedding party between the big moments.'),
 ('rehearsal-dinners', 'Rehearsal dinners', 'Gather the people who matter most for a sunset meal on the shore before the wedding day.'),
 ('culinary', 'Culinary experiences', 'Oyster roasts, Low Country boils and chef-led tables built around the Georgia coast.'),
 ('mahjong', 'Mahjong retreats', 'Tiles, good company and an island breeze. A day of play with a long lunch and the water all around.'),
 ('wellness-gatherings', 'Wellness gatherings', 'Mornings on the water, unhurried walks and a menu that restores. Designed around your group’s practice.'),
 ('custom', 'Specialty and customized events', 'If you can imagine it on a private island, ask us. Many of our best days began as an unusual request.'),
]

ITINS = [
 ('taste-of-the-coast', 'A Taste of the Coast', 'fire-grilled-island-feast', 'Steak, sausage and vegetables cooking over open fire on the island',
  'A scenic boat crossing, a guided walk across the island, a traditional oyster roast or Low Country boil, and the ride home.'),
 ('golden-hour', 'Golden Hour on the Key', 'marsh-glow', 'Evening light glowing across the salt marsh',
  'An afternoon arrival, curated coastal dining on the shore, the sunset over the sound, and a scenic return by water.'),
 ('discover-the-key', 'Discover the Key', 'exploring-the-oyster-reef', 'A father and daughter examining shells on the oyster reef',
  'The island’s history, wildlife watching, time on the reef at low tide, and a coastal picnic made for your group.'),
]
ITIN_PICKS = {'taste-of-the-coast': ['private-island-days', 'oyster-reef-roasts', 'low-country-boils'],
              'golden-hour': ['sunset-experiences', 'private-chef'],
              'discover-the-key': ['history-ecology', 'wildlife', 'bird-watching']}

def itin_card(slug, name, ph, alt, text):
    return (f'<article class="itin">{photo(ph, alt, "(max-width:860px) 100vw, 33vw", ratio="r-32")}'
            f'<h3>{name}</h3><p>{text}</p><a class="textlink" href="inquire.html#it-{slug}" data-cta="itin-{slug}">Plan a day like this</a></article>')

PARTNER_OPTS = ['Refer hotel or resort guests', 'Offer experiences through our concierge desk', 'Host a group, program or incentive trip', 'Plan events for clients', 'Add an island experience to rental stays', 'Not sure yet, let’s talk']

INTERESTS = [(x['slug'], x['name']) for x in XP] + [(s, n) for s, n, _ in EVENTS]

# ---------------------------------------------------------------- pages

def page_home():
    p = dict(key='home', file='index.html', path='/', og='island-across-calm-water', bodyclass='home',
        title='Little Raccoon Key | Private Island in Georgia’s Golden Isles',
        desc='An island of your own. Private island experiences, events and coastal gatherings near Jekyll Island and St. Simons Island, Georgia, arranged personally by inquiry.',
        preload='<link rel="preload" as="image" href="assets/photos/island-across-calm-water-1600.webp" imagesrcset="assets/photos/island-across-calm-water-800.webp 800w, assets/photos/island-across-calm-water-1600.webp 1553w" imagesizes="100vw">',
        ld=graph({"@type": "WebSite", "name": "Little Raccoon Key", "url": SITE + "/"}))
    body = f'''<main id="main">
<section class="hero" aria-labelledby="hero-h">
 {photo('island-across-calm-water', 'Little Raccoon Key seen across calm water beneath tall summer clouds', eager=True)}
 <div class="hero-copy"><div class="wrap">
  <h1 id="hero-h">An Island of Your Own.</h1>
  <p class="sub">Discover a private island in Georgia&rsquo;s Golden Isles, where extraordinary gatherings and coastal experiences are thoughtfully curated around you.</p>
  <div class="btn-row"><a class="btn btn-gold" href="inquire.html" data-cta="hero-plan">Plan Your Experience</a><a class="btn btn-line" href="the-island.html" data-cta="hero-discover">Discover the Island</a></div>
 </div></div>
 <div class="hero-foot"><div class="wrap"><span>The Golden Isles, Georgia</span><span>By private arrangement</span></div></div>
</section>

<section class="band intro" aria-labelledby="intro-h">
 <div class="wrap">
  <div class="grid">
   <div class="stmt"><span class="kicker">Welcome to Little Raccoon Key</span><h2 id="intro-h">40 Acres. Entirely Yours.</h2></div>
   <div class="body"><p>Oyster dunes, spartina savannah and maritime forest on an uninhabited reef island, a short boat ride from Jekyll Island. It is a place to escape for an afternoon, to explore a shoreline older than any map of it, to celebrate the moments that deserve more than a banquet room, and to reconnect with the people beside you.</p><p class="muted">Every visit is arranged personally. Tell us who is coming and what you hope to feel, and we will shape the day around you.</p></div>
  </div>
  <dl class="facts">
   <div><dt>The Golden Isles</dt><dd>Near Jekyll Island and St. Simons Island, Georgia</dd></div>
   <div><dt>About ten minutes</dt><dd>By boat from Jekyll Island</dd></div>
   <div><dt>Wholly private</dt><dd>The island is reserved for your group alone</dd></div>
   <div><dt>Morning to sunset</dt><dd>Daytime experiences and gatherings</dd></div>
  </dl>
 </div>
</section>

<section class="band shell" aria-labelledby="xp-h">
 <div class="wrap">
  <div class="sec-head"><div><span class="kicker">Explore our experiences</span><h2 id="xp-h">Three ways to begin</h2></div><a class="textlink" href="experiences.html">See every experience</a></div>
  <div class="trio">
   <a href="experiences.html#private-island-days" data-cta="card-days">{photo('guests-walking-the-island','Two guests walking the island’s shell beach','(max-width:860px) 100vw, 33vw')}<h3>Private Island Days</h3><p>Cross the sound and spend the day on a shoreline that is entirely yours.</p></a>
   <a href="experiences.html#sunset-experiences" data-cta="card-sunset">{photo('sabal-palm-sunset','A sabal palm silhouetted against the sunset over the sound','(max-width:860px) 100vw, 33vw').replace('<img ','<img style="object-position:60% 85%" ')}<h3>Sunset Experiences</h3><p>The last light over the Golden Isles, a toast on the shell beach, and a boat ride home.</p></a>
   <a href="private-events.html" data-cta="card-events">{photo('chef-cooking-over-open-fire','A chef cooking over the open-fire grill on the island','(max-width:860px) 100vw, 33vw')}<h3>Private Events</h3><p>Celebrations, retreats and gatherings on an island reserved for your guests.</p></a>
  </div>
 </div>
</section>

<section class="gather" aria-labelledby="gather-h">
 {photo('cloud-reflections-st-simons-sound','Clouds reflected on glassy water in the sound beside the island')}
 <div class="wrap"><div class="copy">
  <span class="kicker" style="color:#E9D3A4">Gather somewhere extraordinary</span>
  <h2 id="gather-h">A venue with a horizon instead of walls.</h2>
  <p style="margin-top:18px">When the setting is an island, the gathering becomes the story people tell afterward. We coordinate the crossing, the table, the activities and the timing so you can simply arrive.</p>
  <ul class="ticks"><li>Corporate gatherings and client entertaining</li><li>Birthdays, anniversaries and wedding weekend celebrations</li><li>Country club and yacht club outings</li><li>Curated group experiences built around your interests</li></ul>
  <div class="btn-row"><a class="btn btn-gold" href="inquire.html#event" data-cta="gather-event">Inquire About an Event</a><a class="btn btn-line" href="private-events.html">Private Events</a></div>
 </div></div>
</section>

<section class="band taste" aria-labelledby="taste-h">
 <div class="wrap"><div class="grid">
  <div class="m1">{photo('fire-grilled-island-feast','Steak, sausage and vegetables cooking over open fire on the island','(max-width:860px) 100vw, 50vw', ratio='r-45')}</div>
  <div class="m2">{photo('skewers-over-the-fire','Skewers of vegetables and meat roasting over the island fire pit','(max-width:860px) 50vw, 25vw', ratio='r-34')}</div>
  <div class="m3">{photo('ancient-oyster-shells-in-hand','A guest holding oyster shells from the island’s reef','(max-width:860px) 50vw, 25vw', ratio='r-34')}</div>
  <div class="copy">
   <span class="kicker">A taste of the Georgia coast</span>
   <h2 id="taste-h">Oysters by the reef, shrimp from the sound, fire on the shore.</h2>
   <p style="margin-top:18px">The table is part of the island. Oyster roasts with shucking lessons, Low Country boils poured out for the whole group, and private chefs cooking over live fire with local white shrimp, blue crab and Georgia-grown produce. Every menu is written for the people eating it.</p>
   <div class="btn-row"><a class="btn btn-line" href="experiences.html#oyster-reef-roasts" data-cta="taste-xp">Request an Experience</a></div>
  </div>
 </div></div>
</section>

<section class="band shell" aria-labelledby="journey-h">
 <div class="wrap">
  <div class="spread">
   <div class="media">{photo('little-raccoon-key-boat-on-shore','The Little Raccoon Key boat pulled up on the island’s shell shoreline','(max-width:860px) 100vw, 58vw', ratio='r-32')}</div>
   <div class="copy">
    <span class="kicker">The journey</span>
    <h2 id="journey-h">The day begins on the water.</h2>
    <p style="margin-top:18px">From the marina it is a short, beautiful crossing. Watch for dolphins in the channel and pelicans diving off the bow, with St. Simons, Jekyll and Cumberland Islands and the Sidney Lanier Bridge on the horizon. Your captain shares the marine life and history of the sound on the way.</p>
   </div>
  </div>
  <div class="geo">
   {region_map()}
   <div class="geo-copy"><h3 class="geo-h">Where you are</h3><p class="muted">Little Raccoon Key lies in the waters of the Golden Isles, a short ride from Jekyll Island, with St. Simons Island, Sea Island and the port city of Brunswick close by.</p>
  <div class="partners-mini stack">
   <div><h3>Anchor Excursions</h3><p>Golden Isles boat specialists who provide our transportation and narrated crossings, with captains who know these waters and their history.</p></div>
   <div><h3>Turtle Tides</h3><p>A locally owned watersport company at the historic Jekyll Island Wharf, guiding paddling and on-the-water experiences around the island.</p></div>
   </div>
  </div>
  </div>
 </div>
</section>

<section class="band" aria-labelledby="hp-h">
 <div class="wrap"><div class="spread flip">
  <div class="media">{photo('couple-overlooking-sound','Two guests standing on the shoreline looking out over the sound','(max-width:860px) 100vw, 58vw', ratio='r-32')}</div>
  <div class="copy">
   <span class="kicker">Hospitality partnerships</span>
   <h2 id="hp-h">Offer your guests something they cannot find anywhere else.</h2>
   <p style="margin-top:18px">We work with hotels, concierges, event planners, private clubs and travel advisors across the Golden Isles to give their guests a private island experience, planned and hosted by us, with an ongoing referral relationship.</p>
   <ul class="who"><li>Hotels and resorts</li><li>Concierge teams</li><li>Event planners</li><li>Private clubs</li><li>Travel advisors</li></ul>
   <div class="btn-row"><a class="btn btn-gold" href="partnerships.html" data-cta="home-partnership">Explore a Partnership</a></div>
  </div>
 </div></div>
</section>
''' + testimonials_block() + closing('palm-silhouette-sunset', 'Sabal palms silhouetted against a golden sunset over the water') + '</main>'
    return p, body

def page_island():
    p = dict(key='island', file='the-island.html', path='/the-island', og='island-shoreline-summer-clouds',
        title='The Island | Little Raccoon Key, a Private Island in Georgia',
        desc='The story of Little Raccoon Key: an uninhabited reef island near Jekyll Island with ancient oyster reefs, spartina marsh, dolphins and shorebirds, and centuries of coastal history.',
        ld=graph(crumbs('The Island', '/the-island')))
    body = f'''<main id="main">
{phero('island-shoreline-summer-clouds','The green shoreline of Little Raccoon Key beneath towering summer clouds','The Island','A reef island, older than its history.','Little Raccoon Key is a small, uninhabited island in Georgia’s Golden Isles. We look after it, and we share it with a few guests at a time.','50% 70%')}

<section class="band" aria-labelledby="loc-h"><div class="wrap chapter">
 <div class="label"><h2 id="loc-h">Where it is</h2></div>
 <div class="text">
  <p class="lede">The island lies in the sound beside Jekyll Island, about ten minutes by boat from Jekyll and a short ride from St. Simons Island.</p>
  <p>From its shoreline you can see St. Simons, Jekyll and Cumberland Islands and the Sidney Lanier Bridge. Close enough to the mainland that you still have a phone signal; far enough that you will not want to use it. The island is reached only by boat, and only by arrangement.</p>
  {photo('salt-marsh-and-maritime-forest','Spartina marsh meeting the island’s maritime forest under summer clouds','(max-width:860px) 100vw, 58vw', ratio='r-169')}
 </div>
</div></section>

<section class="band shell" aria-labelledby="hist-h"><div class="wrap chapter">
 <div class="label"><h2 id="hist-h">A long human story</h2></div>
 <div class="text">
  <p class="lede">People have gathered here for a very long time. Native peoples of the Georgia coast, including the Guale and Timucua, harvested these waters, and shell middens and mounds still shape the island.</p>
  <p>French, Spanish and English explorers followed, and today Little Raccoon Key is a place of conservation and quiet discovery.</p>
  <div class="note">The island’s cultural sites are protected. On a guided walk we will show you how to read the shell middens. Please look, photograph and leave everything in place.</div>
  <div class="duo">{photo('oyster-shell-dunes','Ridges of ancient oyster shell along the shoreline','(max-width:560px) 100vw, 30vw', ratio='r-45')}{photo('whelk-shells-on-the-beach','Whelk and oyster shells collected on the island’s beach','(max-width:560px) 100vw, 30vw', ratio='r-45')}</div>
 </div>
</div></section>

<section class="band" aria-labelledby="land-h"><div class="wrap chapter">
 <div class="label"><h2 id="land-h">Natural landscapes</h2></div>
 <div class="text">
  <p class="lede">Spartina grass savannah, ridges of oyster shell, shell beaches, tidal pools and pockets of maritime forest, all in about forty acres.</p>
  <p>The landscape changes with every tide. Low water reveals reefs and pools; high water fills the marsh and brings the sound right up to the shore. Maritime trees and sabal palms shelter the higher ground, and in season the dunes are stitched with railroad vine and wildflowers.</p>
  <div class="duo">{photo('spartina-grass','Tall spartina grass on the island’s marsh edge','(max-width:560px) 100vw, 30vw', ratio='r-11')}{photo('coastal-wildflowers','Yellow wildflowers growing among the shells','(max-width:560px) 100vw, 30vw', ratio='r-11')}</div>
 </div>
</div></section>

<section class="band shell" aria-labelledby="wild-h"><div class="wrap chapter">
 <div class="label"><h2 id="wild-h">Wildlife and marine life</h2></div>
 <div class="text">
  <p class="lede">The waters between Jekyll Island and Little Raccoon Key are full of life, and it is common to see dolphins travelling past the island.</p>
  <ul class="wild"><li>Pods of dolphin</li><li>Diving pelicans</li><li>Migratory shorebirds</li><li>Wading shorebirds</li><li>Blue crabs</li><li>Fiddler crabs</li><li>Dozens of species of fish</li><li>Sea turtles on the crossing</li><li>Whelks and shellfish</li></ul>
  <div class="duo">{photo('fresh-catch-in-cast-net','Small fish caught in a cast net on the shell beach','(max-width:560px) 100vw, 30vw', ratio='r-32')}{photo('cast-net-on-the-shoreline','A guide throwing a cast net from the shoreline','(max-width:560px) 100vw, 30vw', ratio='r-32')}</div>
 </div>
</div></section>

<section class="band" aria-labelledby="reef-h"><div class="wrap chapter">
 <div class="label"><h2 id="reef-h">The oyster reefs</h2></div>
 <div class="text">
  <p class="lede">Little Raccoon Key is a reef island, and its foundation is oyster shell laid down over a very long time.</p>
  <p>The reefs filter the water, shelter young fish and crabs, and hold the shoreline together. Every visit includes time with them and a lesson in how they work.</p>
  {photo('exploring-the-oyster-reef','A father and daughter examining shells on the oyster reef','(max-width:860px) 100vw, 58vw', ratio='r-32')}
  <div class="note">Oyster shell is sharp. We recommend closed-toe water shoes or boots for walking on the reefs.</div>
 </div>
</div></section>

<section class="band sand" aria-labelledby="cons-h"><div class="wrap chapter">
 <div class="label"><h2 id="cons-h">Conservation</h2></div>
 <div class="text">
  <p class="lede">The island is uninhabited, and we intend to keep it that way.</p>
  <p>Our first responsibility is to protect the marine, land and bird life that make Little Raccoon Key unlike anywhere else, and to preserve its cultural heritage. We keep groups private and visits unhurried, we leave the island as we found it, and we share what we learn with every guest who crosses.</p>
 </div>
</div></section>

<section class="band" aria-labelledby="arr-h"><div class="wrap"><div class="spread">
 <div class="media">{photo('little-raccoon-key-boat-on-shore','The Little Raccoon Key boat resting on the island’s shoreline','(max-width:860px) 100vw, 58vw', ratio='r-32')}</div>
 <div class="copy"><span class="kicker">Arriving by boat</span><h2 id="arr-h">Every visit starts with the crossing.</h2>
  <p style="margin-top:18px">You will meet your captain at the marina and cross the sound in about ten minutes, with marine history and biology on the way. The boat comes right up to the shell beach, and the island is yours from the moment you step off.</p>
 </div>
</div></div></section>

'''+press_block()+f'''<section class="band marsh" aria-labelledby="op-h"><div class="wrap">
 <span class="kicker">Operating partners</span>
 <h2 id="op-h">The people who bring the island to life.</h2>
 <p style="margin-top:18px;max-width:60ch">Two trusted Golden Isles operators work alongside us on every experience, so that the crossing, the time on the water and the day on the island are handled by people who know this coast intimately.</p>
 <div class="partner">
  <article><h3>Anchor Excursions</h3><p>Based on St. Simons Island, Anchor Excursions runs boat tours, ferry crossings and sunset cruises across the Golden Isles, with captains who share the history and ecology of these waters. They provide transportation to and from Little Raccoon Key and help coordinate the experiences on the island.</p></article>
  <article><h3>Turtle Tides</h3><p>A locally owned and operated watersport company at the historic Jekyll Island Wharf Marina, Turtle Tides offers guided tours on the water. They bring paddling, exploration and time on the sound into our experiences.</p></article>
 </div>
</div></section>
''' + closing('marsh-sunset-golden-isles', 'The sun setting over the salt marsh beside Little Raccoon Key', line='See it for yourself.') + '</main>'
    return p, body

def page_experiences():
    trips = [{"@type": "TouristTrip", "name": x['name'], "description": x['body'], "url": f"{SITE}/experiences#{x['slug']}",
              "provider": {"@id": SITE + "/#lrk"}} for x in XP]
    p = dict(key='experiences', file='experiences.html', path='/experiences', og='guests-walking-the-island',
        title='Experiences | Private Island Day Trips, Oyster Roasts & Sunset Experiences in Georgia',
        desc='Private island day trips, sunset experiences, oyster reef roasts, Low Country boils, private chefs, fishing, history and wildlife tours near Jekyll Island and St. Simons, Georgia.',
        ld=graph(crumbs('Experiences', '/experiences'), {"@type": "ItemList", "name": "Little Raccoon Key experiences", "itemListElement": [{"@type": "ListItem", "position": i+1, "item": t} for i, t in enumerate(trips)]}))
    idx = ''.join(f'<a href="#{x["slug"]}">{x["name"]}</a>' for x in XP)
    rows = ''
    for i, x in enumerate(XP):
        pr = SET['pricing']['items'].get(x['slug']) if SET['pricing']['approved'] else None
        price = f'<p class="price">{E(pr)}</p>' if pr else ''
        rows += f'''<section class="xp" id="{x['slug']}" aria-labelledby="h-{x['slug']}"><div class="wrap"><div class="spread{' flip' if i % 2 else ''}">
 <div class="media">{photo(x['photo'], x['alt'], '(max-width:860px) 100vw, 58vw')}</div>
 <div class="copy"><h2 id="h-{x['slug']}">{x['name']}</h2><p>{x['body']}</p><p class="inc"><strong>Can include:</strong> {x['inc']}</p>{price}
  <div class="btn-row"><a class="btn btn-gold" href="inquire.html#xp-{x['slug']}" data-cta="xp-{x['slug']}">Request an Experience</a></div></div>
</div></div></section>
'''
    body = f'''<main id="main">
{phero('island-across-calm-water','Little Raccoon Key on the horizon across calm water','Experiences','Shaped around the people you bring.','Each experience below is a starting point. Combine them, change them, or ask for something entirely your own, and we will plan the day around your group’s interests.','50% 65%', btns='<a class="btn btn-gold" href="inquire.html#experience" data-cta="xp-hero">Request an Experience</a><a class="btn btn-line" href="#private-island-days">Browse experiences</a>')}
<nav class="index" aria-label="Experiences"><div class="scroll">{idx}</div></nav>
{rows}
<section class="band shell" aria-labelledby="it-h"><div class="wrap">
 <div class="sec-head"><div><span class="kicker">Signature days</span><h2 id="it-h">How the pieces come together</h2></div><p class="small muted" style="max-width:38ch">Sample days for inspiration, not fixed packages. Every visit is planned around your group.</p></div>
 <div class="itins">{''.join(itin_card(*i) for i in ITINS)}</div>
</div></section>
''' + closing('sabal-palm-sunset', 'A sabal palm silhouetted against the setting sun') + '</main>'
    return p, body

def page_events():
    p = dict(key='events', file='private-events.html', path='/private-events', og='marsh-under-dramatic-sky',
        title='Private Events | Private Island Events near Jekyll Island & St. Simons, Georgia',
        desc='Host corporate retreats, club outings, celebrations, wedding weekend gatherings and rehearsal dinners on a private island in Georgia’s Golden Isles. Transportation, food and itinerary coordinated.',
        ld=graph(crumbs('Private Events', '/private-events'), {"@type": "Service", "name": "Private island events", "serviceType": "Private event venue and event coordination", "provider": {"@id": SITE + "/#lrk"}, "areaServed": "Golden Isles, Georgia"}))
    occ = ''.join(f'<div class="occasion" id="{s}"><h3>{n}</h3><p>{d}</p></div>' for s, n, d in EVENTS)
    body = f'''<main id="main">
{phero('marsh-under-dramatic-sky','The salt marsh and shoreline of Little Raccoon Key beneath a sweeping evening sky','Private Events','Your Occasion. Your Island.','An extraordinary alternative to the ballroom, the clubhouse and the restaurant private room. The island is reserved for your guests alone.','50% 60%', btns='<a class="btn btn-gold" href="inquire.html#event" data-cta="events-hero">Inquire About an Event</a><a class="btn btn-line" href="#occ-h">Occasions we host</a>')}

<section class="band" aria-labelledby="alt-h"><div class="wrap"><div class="spread">
 <div class="copy"><h2 id="alt-h">A setting your guests will talk about for years.</h2>
  <p style="margin-top:18px">Traditional venues offer a room. Little Raccoon Key offers a crossing over open water, a shoreline with no one else on it, a table set on the sand and a sunset over the Golden Isles. We handle the details so that you can be a guest at your own event.</p>
  <div class="btn-row"><a class="btn btn-gold" href="inquire.html#event" data-cta="events-top">Inquire About an Event</a>{brochure_btn('events', 'Download the private events brochure', 'brochure-events')}</div></div>
 <div class="media"><div class="mosaic">
  <div class="a">{photo('island-picnic-spread','Platters of food laid out on linens on the shell beach','(max-width:700px) 100vw, 30vw', ratio='r-34')}</div>
  <div class="b">{photo('hanging-fire-grill','Vegetables and meat suspended over the island’s hanging fire grill','(max-width:700px) 58vw, 24vw', ratio='r-34')}</div>
  <div class="c">{photo('fireside-toast-at-dusk','Guests toasting beside a fire at dusk','(max-width:700px) 42vw, 18vw', ratio='r-34')}</div>
 </div></div>
</div></div></section>

'''+table_strip()+f'''<section class="band shell" aria-labelledby="occ-h"><div class="wrap">
 <span class="kicker">Occasions we host</span><h2 id="occ-h">Gatherings made for an island</h2>
 <div class="occasions">{occ}</div>
</div></section>

<section class="band" aria-labelledby="co-h"><div class="wrap">
 <span class="kicker">One point of contact</span><h2 id="co-h">We coordinate the complete experience.</h2>
 <div class="coord">
  <div><h3>Transportation</h3><p>Boat transfers to and from the island with experienced Golden Isles captains, timed around your schedule.</p></div>
  <div><h3>Food and drink</h3><p>Oyster roasts, Low Country boils, private chefs and menus written for your guests and any dietary needs.</p></div>
  <div><h3>Activities</h3><p>Island walks, reef and history tours, fishing, wildlife and time on the water, mixed to suit your group.</p></div>
  <div><h3>Your itinerary</h3><p>A personalized plan for the day, from arrival at the marina to the last boat home.</p></div>
 </div>
</div></section>

'''+case_studies_block()+f'''<section class="band sand" aria-labelledby="how-h"><div class="wrap">
 <h2 id="how-h">How planning works</h2>
 <ol class="steps">
  <li><h3>Tell us about it</h3><p>Share the occasion, the date, your guests and anything you are hoping for.</p></li>
  <li><h3>A planning call</h3><p>We talk through ideas, timing and logistics, and answer every question.</p></li>
  <li><h3>Your proposal</h3><p>You receive a tailored plan and proposal to review and refine.</p></li>
  <li><h3>Your day</h3><p>We coordinate the crossing, the table and every detail on the island.</p></li>
 </ol>
</div></section>
''' + closing('dusk-over-salt-marsh', 'Rose and violet clouds at dusk over the salt marsh', line='Let&rsquo;s plan your occasion.', btn='Inquire About an Event', href='inquire.html#event', cta='events-closing') + '</main>'
    return p, body

def page_partners():
    types = [
     ('Luxury hotels and resorts', 'Give guests an experience no other property in the region can offer, without adding operations of your own.'),
     ('Concierge teams', 'A reliable, beautifully run answer to “what is truly special here?”, with one contact who handles every detail.'),
     ('Destination management companies', 'A private island component for incentive trips, programs and groups visiting the Golden Isles.'),
     ('Event planners', 'A distinctive setting for welcome parties, rehearsal dinners, client events and corporate offsites.'),
     ('Private clubs', 'Member outings, family days and culinary evenings that stand apart on the club calendar.'),
     ('Travel advisors', 'A bookable-by-inquiry experience that makes a Georgia coast itinerary memorable.'),
     ('Luxury vacation rental companies', 'An exclusive add-on that turns a beautiful house into an unforgettable stay.'),
    ]
    tl = ''.join(f'<div><h3>{n}</h3><p>{d}</p></div>' for n, d in types)
    p = dict(key='partners', file='partnerships.html', path='/partnerships', og='cloud-reflections-st-simons-sound',
        title='Partnerships | Private Island Experiences for Hotels, Concierges & Planners | Little Raccoon Key',
        desc='Partner with Little Raccoon Key to offer guests private island experiences in Georgia’s Golden Isles. For hotels, concierge teams, DMCs, event planners, private clubs and travel advisors.',
        ld=graph(crumbs('Partnerships', '/partnerships')))
    body = f'''<main id="main">
{phero('cloud-reflections-st-simons-sound','Clouds mirrored on still water in the sound beside the island','Partnerships','A private island for your guests.','For hotels, concierges, planners, clubs and advisors who want to offer something genuinely rare on the Georgia coast.','50% 55%')}

<section class="band" aria-labelledby="why-h"><div class="wrap"><div class="spread">
 <div class="copy"><h2 id="why-h">Enhance what you offer, with none of the operations.</h2>
  <p style="margin-top:18px">Your guests ask for the best of the Golden Isles. Little Raccoon Key gives you an answer that no one else can: an entire island, a boat crossing, a curated day and a table on the shore. We plan, host and coordinate everything, and we keep you informed from first inquiry to final farewell.</p>
  <ul class="ticks"><li>A distinctive experience that reflects well on your brand</li><li>Personal planning for every referral, with one point of contact</li><li>Transportation, food and activities handled end to end</li><li>An ongoing referral relationship, with terms agreed with each partner</li></ul>
  <div class="btn-row"><a class="btn btn-gold" href="inquire.html#partnership" data-cta="partners-top">Explore a Partnership</a>{brochure_btn('partnership', 'Download the partnership brochure', 'brochure-partnership')}</div></div>
 <div class="media">{photo('chef-cooking-over-open-fire','A chef cooking for guests over the open-fire grill on the island','(max-width:860px) 100vw, 58vw', ratio='r-45')}</div>
</div></div></section>

<section class="band shell" aria-labelledby="pt-h"><div class="wrap">
 <span class="kicker">Who we work with</span><h2 id="pt-h">Built for hospitality professionals</h2>
 <div class="ptypes">{tl}</div>
</div></section>

<section class="band" aria-labelledby="pp-h"><div class="wrap">
 <div class="sec-head"><div><span class="kicker">Ideas for your programming</span><h2 id="pp-h">Ways partners can use the island</h2></div><p class="small muted" style="max-width:40ch">Examples of offerings we can plan with you. Each is shaped around your guests or members.</p></div>
 <ul class="programs">
  <li><h3>Member oyster roasts</h3><p>A country club or yacht club afternoon of oysters by the reef and a crossing members will talk about.</p></li>
  <li><h3>Resort sunset excursions</h3><p>A late-afternoon departure, dining on the shore and the sunset over the sound, offered through your concierge.</p></li>
  <li><h3>Corporate incentive outings</h3><p>A reward trip or offsite day that no other venue in the region can match.</p></li>
  <li><h3>Seasonal private dining</h3><p>Chef-led tables built around the coast’s seasons, for small groups of guests or members.</p></li>
  <li><h3>Wedding weekend gatherings</h3><p>Welcome parties and farewell gatherings for couples you are already planning for.</p></li>
  <li><h3>Recurring member events</h3><p>A standing island day on your calendar, planned once and repeated through the season.</p></li>
 </ul>
</div></section>

<section class="band shell" aria-labelledby="pw-h"><div class="wrap">
 <h2 id="pw-h">How a partnership works</h2>
 <ol class="steps">
  <li><h3>An introduction</h3><p>A short conversation about your guests, your calendar and what would serve them best.</p></li>
  <li><h3>Your offering</h3><p>We agree the experiences you will present and the simplest way to refer guests.</p></li>
  <li><h3>We host</h3><p>Each referral receives personal planning and a seamless day on the island.</p></li>
  <li><h3>Ongoing</h3><p>We keep you informed, share feedback and grow the relationship together.</p></li>
 </ol>
</div></section>

<section class="band marsh" aria-labelledby="pm-h"><div class="wrap"><div class="spread flip">
 <div class="media">{photo('little-raccoon-key-boat-on-shore','The Little Raccoon Key boat at the island’s shoreline','(max-width:860px) 100vw, 58vw', ratio='r-32')}</div>
 <div class="copy"><h2 id="pm-h">Backed by experienced Golden Isles operators.</h2>
  <p style="margin-top:18px">Transportation and on-the-water experiences are delivered with Anchor Excursions and Turtle Tides, so your guests are in the hands of local captains and guides who know these waters well.</p></div>
</div></div></section>
''' + closing('marsh-sunset-golden-isles', 'Sunset over the salt marsh and sound', line='Let&rsquo;s talk about your guests.', btn='Explore a Partnership', href='inquire.html#partnership', cta='partners-closing') + '</main>'
    return p, body

GALLERY = [
 ('island-across-calm-water','island journey','Little Raccoon Key across calm water'),
 ('marsh-sunset-golden-isles','sunsets','Sunset over the salt marsh'),
 ('little-raccoon-key-boat-on-shore','journey','The island boat on the shell beach'),
 ('chef-cooking-over-open-fire','culinary','Cooking over open fire'),
 ('oyster-shell-dunes','island shore','Dunes of ancient oyster shell'),
 ('cloud-reflections-st-simons-sound','journey','Clouds reflected in the sound'),
 ('exploring-the-oyster-reef','shore wildlife','Exploring the oyster reef'),
 ('fire-grilled-island-feast','culinary','A fire-grilled island feast'),
 ('palm-silhouette-sunset','sunsets','Sabal palms at sunset'),
 ('guests-walking-the-island','gatherings island','Walking the island'),
 ('salt-marsh-and-maritime-forest','island','Marsh and maritime forest'),
 ('cast-net-on-the-shoreline','wildlife shore','Casting a net from the shore'),
 ('shared-meal-on-the-beach','gatherings culinary','A shared meal on the beach'),
 ('dusk-over-salt-marsh','sunsets island','Dusk over the salt marsh'),
 ('ancient-oyster-shells-in-hand','shore','Ancient oyster shells'),
 ('fishing-from-the-marsh-edge','wildlife','Fishing from the marsh edge'),
 ('fireside-toast-at-dusk','gatherings','A fireside toast at dusk'),
 ('island-shoreline-summer-clouds','island journey','The island under summer clouds'),
 ('hanging-fire-grill','culinary','The hanging fire grill'),
 ('young-explorer-wading','wildlife','A young explorer wading'),
 ('sabal-palm-sunset','sunsets','Palm and sun over the sound'),
 ('couple-overlooking-sound','gatherings','Looking out over the sound'),
 ('whelk-shells-on-the-beach','shore','Whelk shells on the beach'),
 ('grilled-coastal-fare','culinary','Coastal fare on the grill'),
 ('marsh-at-first-light','island sunsets','First light over tide pools'),
 ('fresh-catch-in-cast-net','wildlife','The morning’s catch'),
 ('hand-in-hand-on-the-shore','gatherings','Hand in hand on the shore'),
 ('spartina-grass','island','Spartina grass'),
 ('island-table-service','culinary gatherings','Table service on the island'),
 ('shell-beach-path','shore','The shell beach path'),
 ('railroad-vine-on-the-dunes','island','Railroad vine on the dunes'),
 ('marsh-under-dramatic-sky','island','The marsh under a dramatic sky'),
 ('family-discovery','gatherings','Family discovery'),
 ('tidal-reef-at-low-tide','shore wildlife','The reef at low tide'),
 ('evening-on-the-shoreline','gatherings sunsets','Evening on the shoreline'),
 ('sunrise-through-the-cedars','island','Sunrise through the cedars'),
 ('island-shoreline-curve','shore','The curve of the shoreline'),
 ('coastal-wildflowers','island','Coastal wildflowers'),
 ('driftwood-over-the-marsh','island','Driftwood over the marsh'),
 ('quiet-moment-on-the-shore','gatherings','A quiet moment on the shore'),
 ('shell-path-to-the-water','shore','Shell path to the water'),
 ('marsh-glow','sunsets island','Evening glow on the marsh'),
 ('skewers-over-the-fire','culinary','Skewers over the fire'),
 ('chef-board-on-striped-linen','culinary','A chef’s board on striped linen'),
 ('island-picnic-spread','culinary gatherings','A picnic spread on the shell beach'),
]

def page_gallery():
    seen = set(); tiles = ''
    for slug, cat, alt in GALLERY:
        if not cat or slug in seen: continue
        seen.add(slug); m = META[slug]; w = 800 if m['w'] > 800 else m['w']; h = round(m['h'] * w / m['w'])
        tiles += (f'<button type="button" data-cat="{cat}" data-full="assets/photos/{slug}-1600.webp" aria-label="Enlarge: {E(alt)}">'
                  f'<img src="assets/photos/{slug}-800.webp" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{E(alt)}"></button>')
    cats = [('all', 'All'), ('island', 'The island'), ('shore', 'Shoreline and reefs'), ('sunsets', 'Sunsets'), ('journey', 'The journey'), ('wildlife', 'Wildlife and fishing'), ('culinary', 'Culinary'), ('gatherings', 'Gatherings')]
    chips = ''.join(f'<button type="button" class="chip" data-f="{k}" aria-pressed="{"true" if k=="all" else "false"}">{n}</button>' for k, n in cats)
    p = dict(key='gallery', file='gallery.html', path='/gallery', og='island-across-calm-water',
        title='Gallery | Little Raccoon Key Private Island, Golden Isles of Georgia',
        desc='Photographs of Little Raccoon Key: the island, oyster reefs and shell beaches, Golden Isles sunsets, the boat crossing, wildlife, coastal cuisine and gatherings.',
        ld=graph(crumbs('Gallery', '/gallery'), {"@type": "ImageGallery", "name": "Little Raccoon Key gallery", "url": SITE + "/gallery"}))
    body = f'''<main id="main">
<section class="band tight"><div class="wrap">
 <span class="kicker">Gallery</span><h1 style="font-size:clamp(44px,6vw,80px)">The island, as our guests see it.</h1>
 <div class="filters" role="group" aria-label="Filter photographs">{chips}</div>
 <div class="masonry">{tiles}</div>
</div></section>
<div class="lb" role="dialog" aria-modal="true" aria-label="Photograph viewer">
 <div class="lb-top"><span class="lb-cap" aria-live="polite"></span><button class="lb-close" type="button">Close</button></div>
 <div class="lb-stage"></div>
 <div class="lb-bar"><button class="lb-prev" type="button">Previous</button><button class="lb-next" type="button">Next</button></div>
</div>
''' + closing('palm-silhouette-sunset', 'Sabal palms silhouetted against the sunset') + '</main>'
    return p, body

def page_inquire():
    its = lambda slug: ' '.join(k for k, v in ITIN_PICKS.items() if slug in v)
    picks_x = ''.join(f'<label><input type="checkbox" name="interests" value="{E(n)}" data-slug="{s}" data-its="{its(s)}">{n}</label>' for s, n in INTERESTS[:len(XP)])
    itin_names = json.dumps({k: n for k, n, *_ in ITINS})
    cap = SET['capacity']['max_guests']
    guest_hint = (f'We host groups of up to {cap} guests.' if cap else 'An approximate number is fine. We will confirm what the island can comfortably host for your occasion.')
    guest_max = cap or 2000
    faq = ''.join(f'<details><summary>{E(f["q"])}</summary><p>{E(f["a"])}</p></details>' for f in SET['faq'] if f.get('verified'))
    picks_p = ''.join(f'<label><input type="checkbox" name="interests" value="{E(n)}">{n}</label>' for n in PARTNER_OPTS)
    picks_e = ''.join(f'<label><input type="checkbox" name="interests" value="{E(n)}" data-slug="{s}">{n}</label>' for s, n, _ in EVENTS)
    p = dict(key='inquire', file='inquire.html', path='/inquire', og='island-across-calm-water',
        title='Inquire | Plan Your Private Island Experience | Little Raccoon Key',
        desc='Plan a private island experience, event or partnership at Little Raccoon Key in Georgia’s Golden Isles. Share your dates and guests and our team will reply personally.',
        ld=graph(crumbs('Inquire', '/inquire'), {"@type": "ContactPage", "name": "Inquire", "url": SITE + "/inquire"},
                 {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f['q'], "acceptedAnswer": {"@type": "Answer", "text": f['a']}} for f in SET['faq'] if f.get('verified')]}))
    body = f'''<main id="main">
<section class="band tight"><div class="wrap inq">
 <aside class="aside">
  {photo('island-across-calm-water','Little Raccoon Key across calm water beneath summer clouds','(max-width:900px) 100vw, 33vw').replace('<img ','<img style="object-position:42% 60%" ')}
  <span class="kicker">Inquire</span>
  <h1 style="font-size:clamp(40px,4.6vw,60px)">Let&rsquo;s plan something made for you.</h1>
  <p style="margin-top:18px">Every experience on Little Raccoon Key is arranged personally. Share a few details and a member of our team will reply with ideas, availability and next steps.</p>
  <p class="small muted">Prefer email? Write to <a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a></p>
 </aside>
 <div class="formcol">
''' + f'''
 <form class="form" id="inquiry" novalidate data-itins='{E(itin_names)}'>
  <div class="form-alert" role="alert"></div>
  <fieldset>
   <legend>What would you like to plan?</legend>
   <p class="hint">Choose one to see the questions that matter for it.</p>
   <div class="seg">
    <label><input type="radio" name="inquiry_type" value="experience"><span><strong>An experience</strong><small>Island days, sunsets, dining, tours</small></span></label>
    <label><input type="radio" name="inquiry_type" value="event"><span><strong>A private event</strong><small>Celebrations, retreats, club and wedding events</small></span></label>
    <label><input type="radio" name="inquiry_type" value="partnership"><span><strong>A partnership</strong><small>Hotels, concierges, planners, clubs, advisors</small></span></label>
   </div>
  </fieldset>

  <div class="flow" hidden>
  <fieldset data-for="experience">
   <legend>Which experiences interest you?</legend>
   <p class="hint">Choose as many as you like. We will combine them into one day.</p>
   <p class="itin-note" hidden>You chose the sample day <strong data-itin-name></strong>. We have pre-selected its experiences; change anything you like.</p>
   <div class="picks">{picks_x}</div>
  </fieldset>
  <fieldset data-for="event">
   <legend>What are you hosting?</legend>
   <p class="hint">Choose any that apply.</p>
   <div class="picks">{picks_e}</div>
  </fieldset>
  <fieldset data-for="partnership">
   <legend>How would you like to work together?</legend>
   <p class="hint">Choose any that apply.</p>
   <div class="picks">{picks_p}</div>
  </fieldset>

  <fieldset data-for="experience event">
   <legend>Date and guests</legend>
   <div class="row2">
    <div class="field"><label for="f-date">Preferred date <span class="opt">(optional)</span></label><input id="f-date" name="preferred_date" type="date"></div>
    <div class="field"><label for="f-flex">How flexible is your date?</label><select id="f-flex" name="date_flexibility"><option>Fixed date</option><option selected>Flexible by a few days</option><option>Flexible within the month</option><option>Open to suggestions</option></select></div>
   </div>
   <div class="row2">
    <div class="field"><label for="f-guests">Approximate guest count</label><input id="f-guests" name="guest_count" type="number" inputmode="numeric" min="1" max="{guest_max}" data-req-for="experience event" aria-describedby="guest-hint"><span class="hint small" id="guest-hint">{guest_hint}</span><span class="err">Please give an approximate number of guests{f" (up to {cap})" if cap else ""}.</span></div>
    <div class="field"><label for="f-budget">Estimated budget <span class="opt">(optional)</span></label><select id="f-budget" name="budget"><option value="">Prefer to discuss</option><option>Under $1,000</option><option>$1,000 to $2,500</option><option>$2,500 to $5,000</option><option>$5,000 to $10,000</option><option>$10,000 to $25,000</option><option>$25,000 and above</option></select></div>
   </div>
  </fieldset>

  <fieldset>
   <legend>About you</legend>
   <div class="row2">
    <div class="field"><label for="f-first">First name</label><input id="f-first" name="first_name" autocomplete="given-name" required maxlength="80"><span class="err">Please add your first name.</span></div>
    <div class="field"><label for="f-last">Last name</label><input id="f-last" name="last_name" autocomplete="family-name" required maxlength="80"><span class="err">Please add your last name.</span></div>
   </div>
   <div class="row2">
    <div class="field"><label for="f-email">Email address</label><input id="f-email" name="email" type="email" autocomplete="email" required maxlength="160"><span class="err">Please enter an email address we can reply to.</span></div>
    <div class="field"><label for="f-phone">Phone number <span class="opt">(optional)</span></label><input id="f-phone" name="phone" type="tel" autocomplete="tel" maxlength="40"><span class="err">Please check the phone number, including area code.</span></div>
   </div>
   <div class="row2" data-for="event partnership">
    <div class="field"><label for="f-org"><span data-label-for="event">Company or organization <span class="opt">(if applicable)</span></span><span data-label-for="partnership">Organization</span></label><input id="f-org" name="organization" autocomplete="organization" maxlength="120" data-req-for="partnership"><span class="err">Please add your organization.</span></div>
    <div class="field" data-for="partnership"><label for="f-pcat">Type of organization</label><select id="f-pcat" name="partner_category" data-req-for="partnership"><option value="">Select one</option><option>Luxury hotel or resort</option><option>Concierge team</option><option>Destination management company</option><option>Event planner</option><option>Private club</option><option>Travel advisor</option><option>Luxury vacation rental company</option><option>Other</option></select><span class="err">Please choose the closest match.</span></div>
   </div>
   <div class="row2" data-for="partnership">
    <div class="field"><label for="f-title">Your title</label><input id="f-title" name="job_title" autocomplete="organization-title" maxlength="100" data-req-for="partnership"><span class="err">Please add your title.</span></div>
    <div class="field"><label for="f-freq">How often might you bring guests? <span class="opt">(optional)</span></label><select id="f-freq" name="partner_frequency"><option value="">Select one</option><option>A single event to start</option><option>A few times a year</option><option>Monthly</option><option>Weekly in season</option><option>Not sure yet</option></select></div>
   </div>
  </fieldset>

  <fieldset>
   <legend>Anything else</legend>
   <div class="field"><label for="f-details">Additional details <span class="opt">(optional)</span></label><textarea id="f-details" name="details" maxlength="4000" data-ph-experience="Who is coming, what they love, anything you are hoping for, dietary needs, accessibility…" data-ph-event="The occasion, timing, who is coming, the feeling you want, dietary needs, accessibility…" data-ph-partnership="Your property or business, the guests you serve, typical group sizes and seasons…"></textarea></div>
   <div class="field"><label for="f-heard">How did you hear about us? <span class="opt">(optional)</span></label><select id="f-heard" name="heard_about"><option value="">Select one</option><option>Hotel or concierge</option><option>Event planner or travel advisor</option><option>Private club</option><option>Friend or family</option><option>Instagram or Facebook</option><option>Search engine</option><option>Our outreach to your organization</option><option>Other</option></select></div>
  </fieldset>

  <div class="hp" aria-hidden="true"><label for="f-web">Company website</label><input id="f-web" name="company_website" tabindex="-1" autocomplete="off"></div>
  <input type="hidden" name="_started">
  <input type="hidden" name="itinerary">
  <div class="submit"><button class="btn btn-gold" type="submit">Send inquiry</button><p>We use these details only to respond to your inquiry. Nothing is booked or charged until you approve a written proposal.</p></div>
  </div>
 </form>

 <div class="done" role="status">
  <span class="kicker">Inquiry received</span>
  <h2 tabindex="-1">Thank you, <span data-first></span>.</h2>
  <p class="lede" data-done="experience">We will reply personally to <span data-email></span> with ideas and availability for your day on the island.</p>
  <p class="lede" data-done="event">We will reply personally to <span data-email></span> with ideas, availability and a time for a short planning call about your occasion.</p>
  <p class="lede" data-done="partnership">Our partnerships team will reply to <span data-email></span> to arrange an introductory conversation about your guests.</p>
  <p>If your date is close or you would like to talk sooner, write to <a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a>.</p>
  <div class="btn-row"><a class="btn btn-line" href="experiences.html">Keep exploring</a></div>
  <div class="handoff" hidden>
   <p><strong>One last step:</strong> your email app has opened with your inquiry addressed to <a href="mailto:{CONTACT['email']}">{CONTACT['email']}</a>. Press <strong>Send</strong> in your email app to deliver it.</p>
   <p class="small muted">If no email window appeared, copy your inquiry below and email it to {CONTACT['email']}.</p>
   <div class="btn-row" style="margin-top:12px"><button type="button" class="btn btn-gold copy-inq">Copy my inquiry</button><a class="btn btn-line mail-again" href="mailto:{CONTACT['email']}">Open email again</a></div>
   <pre></pre>
  </div>
 </div>
 </div>
</div></section>
<section class="band shell" aria-labelledby="faq-h"><div class="wrap faqwrap">
 <div><span class="kicker">Planning notes</span><h2 id="faq-h">Questions before you inquire</h2><p class="muted" style="margin-top:14px">Every visit is arranged by private inquiry, and Little Raccoon Key hosts daytime experiences only. Anything not answered here, ask us directly.</p></div>
 <div class="faq">{faq}</div>
</div></section>
</main>'''
    return p, body

def page_privacy():
    p = dict(key='privacy', file='privacy.html', path='/privacy', og='island-across-calm-water',
        title='Privacy Notice | Little Raccoon Key', desc='How Little Raccoon Key handles the information you share in an inquiry.', ld=graph(crumbs('Privacy', '/privacy')))
    txt = open(os.path.join(ROOT, 'content/legal/privacy-policy.html')).read()
    txt = re.sub(r'<!--.*?-->', '', txt, flags=re.S)
    return p, f'<main id="main"><section class="band"><div class="wrap legaltext">{txt}</div></section></main>'

PAGES = [page_home, page_island, page_experiences, page_events, page_partners, page_gallery, page_inquire]

def write_map_svg(path):
    vw, vh = MAP['vw'], MAP['vh']
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}">'
           f'<rect width="{vw}" height="{vh}" fill="#C9D6DB"/>'
           f'<path d="{MAP["path"]}" fill="#F9F7F2" fill-rule="evenodd" stroke="#B9C7CC" stroke-width="0.6"/></svg>')
    open(path, 'w').write(svg)

PAGE_FILES = ['index', 'the-island', 'experiences', 'private-events', 'partnerships', 'gallery', 'inquire', 'privacy', 'terms', '404']

ASSET_VER = {}

def finalize(html_text):
    """Production and staging use root-relative clean URLs (/the-island); preview keeps relative .html links.
    CSS and JS links carry a content fingerprint (?v=…) so browsers always fetch a changed file."""
    for name, v in ASSET_VER.items():
        html_text = html_text.replace(f'"assets/{name}"', f'"assets/{name}?v={v}"')
    if MODE == 'preview': return html_text
    pat = '|'.join(PAGE_FILES)
    html_text = re.sub(r'href="index\.html(#[^"]*)?"', lambda m: f'href="/{m.group(1) or ""}"', html_text)
    html_text = re.sub(rf'href="({pat})\.html(#[^"]*)?"', lambda m: f'href="/{m.group(1)}{m.group(2) or ""}"', html_text)
    html_text = re.sub(r'(href|src|srcset|imagesrcset)="assets/', r'\1="/assets/', html_text)
    html_text = re.sub(r'(, |")assets/photos/', r'\1/assets/photos/', html_text)
    return html_text

def main():
    if os.path.exists(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(DIST, 'assets'), ignore=shutil.ignore_patterns('meta.json', '*.txt'))
    write_map_svg(os.path.join(DIST, 'assets/img/golden-isles-map.svg'))
    import hashlib
    for name in ('site.css', 'site.js', 'config.js'):
        ASSET_VER[name] = hashlib.sha1(open(os.path.join(DIST, 'assets', name), 'rb').read()).hexdigest()[:10]
    pages = list(PAGES) + ([page_privacy] if SET['legal']['privacy_policy_approved'] else [])
    urls = []
    for fn in pages:
        p, body = fn()
        out = head(p) + header(p['file']) + body + footer()
        open(os.path.join(DIST, p['file']), 'w').write(finalize(out))
        urls.append(p['path'])
    today = date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
        f'  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n'
    if MODE == 'production':
        open(os.path.join(DIST, 'sitemap.xml'), 'w').write(sm)
        open(os.path.join(DIST, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
        open(os.path.join(DIST, '_headers'), 'w').write('/assets/photos/*\n  Cache-Control: public, max-age=31536000, immutable\n/assets/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
    else:
        open(os.path.join(DIST, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
        open(os.path.join(DIST, '_headers'), 'w').write('/*\n  X-Robots-Tag: noindex, nofollow\n')
    if MODE != 'preview':
        for f in ('_redirects', '.htaccess'):
            shutil.copy(os.path.join(ROOT, 'deploy', f), DIST)
        nf = open(os.path.join(ROOT, 'deploy', '404.html')).read()
        nf = nf.replace('/assets/site.css"', f'/assets/site.css?v={ASSET_VER["site.css"]}"')
        open(os.path.join(DIST, '404.html'), 'w').write(nf.replace('<meta name="robots" content="noindex">', '<meta name="robots" content="noindex">'))
    # owner checklist of unpublished FAQ answers, kept outside the public site
    pend = ['# FAQ answers awaiting owner confirmation', '', 'These are NOT published. Confirm the facts, edit the draft, set "verified": true and replace "draft" with "a" in content/settings.json.', '']
    for f in SET['faq']:
        if not f.get('verified'):
            pend += [f'## {f["q"]}', f'- Confirm: {f["confirm"]}', f'- Draft answer: {f["draft"]}', '']
    open(os.path.join(ROOT, 'docs', 'FAQ_PENDING_APPROVAL.md'), 'w').write('\n'.join(pend))
    import glob
    if not __import__('os').path.exists(os.path.join(ROOT, 'assets/config.js')) or "inquiryEndpoint: ''" in open(os.path.join(ROOT, 'assets/config.js')).read():
        print('NOTE: inquiryEndpoint is empty, so inquiries open the visitor\'s email app addressed to hello@. Connect the Apps Script for direct delivery (docs/BACKEND_SETUP.md).')
    print('built', len(urls), 'pages ->', DIST, f'(mode={MODE})')

if __name__ == '__main__':
    main()
