# Quality assurance report (Staging V3)

Run on the **production build** served with Netlify-equivalent clean URLs and redirects. Automated with Playwright (Chromium, Firefox, WebKit/Safari engine) and axe-core 4.14. **55 browser checks, 0 failed. 25 backend checks, 0 failed.**

## Layout, images and loading (3 screen sizes × 7 pages)

- ✅ desktop /: 15 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ desktop /the-island: 14 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ desktop /experiences: 19 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ desktop /private-events: 12 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ desktop /partnerships: 7 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ desktop /gallery: 50 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ desktop /inquire: 4 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ desktop: console errors=[], failed requests=[]
- ✅ tablet /: 15 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ tablet /the-island: 14 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ tablet /experiences: 19 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ tablet /private-events: 12 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ tablet /partnerships: 7 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ tablet /gallery: 50 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ tablet /inquire: 4 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ tablet: console errors=[], failed requests=[]
- ✅ mobile /: 15 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ mobile /the-island: 14 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ mobile /experiences: 19 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ mobile /private-events: 12 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ mobile /partnerships: 7 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ mobile /gallery: 50 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ mobile /inquire: 4 images, broken=0, horizontal overflow=False, external assets=[]
- ✅ mobile: console errors=[], failed requests=[]

## Accessibility scan (axe-core, WCAG 2 A/AA)

- ✅ /: no serious/critical issues
- ✅ /the-island: no serious/critical issues
- ✅ /experiences: no serious/critical issues
- ✅ /private-events: no serious/critical issues
- ✅ /partnerships: no serious/critical issues
- ✅ /gallery: no serious/critical issues
- ✅ /inquire: no serious/critical issues

## Navigation and keyboard

- ✅ first Tab reaches "Skip to content"
- ✅ header tab order: ['Little Raccoon Key, home', 'Home', 'The Island', 'Experiences', 'Private Events', 'Partnerships', 'Gallery', 'Inquire', 'Plan Your Experience']
- ✅ focus outline visible on focused control
- ✅ mobile drawer opens with Enter, focuses Close, Escape closes and returns focus
- ✅ gallery: Sunsets filter shows 7; lightbox Enter/Arrow/Escape work (Sunset over the salt marsh (1 of 7) -> Sabal palms at sunset (2 of 7))
- ✅ experience index links all resolve to sections (11)

## Inquiry form paths

- ✅ experience via sample-day link: confirmed only after ok:true; itinerary + 3 experiences pre-selected; phone optional. Message: "We will reply personally to avery@example.com with ideas and…"
- ✅ event via #ev- link: occasion pre-selected; event-specific confirmation shown
- ✅ partnership: title + frequency captured, no guest count, partnership confirmation shown
- ✅ server ok:false -> no confirmation; visitor sees the server message plus direct email address
- ✅ 200 response that is not {"ok":true} (e.g. a Google sign-in page) is treated as failure
- ✅ network failure -> clear error with email alternative; inquiry_failed tracked
- ✅ double-click submit sends exactly one request (1)
- ✅ questions hidden until a type is chosen; partnership required fields flagged: ['first_name', 'last_name', 'email', 'organization', 'partner_category', 'job_title']
- ✅ optional phone still validated when filled in
- ✅ preview mode clearly labelled: banner visible, button reads "Preview submission (not sent)"

## Analytics events

- ✅ experience success fires ['generate_lead', 'inquiry_experience']
- ✅ event success fires inquiry_event
- ✅ partnership success fires inquiry_partnership

## Partner referral attribution

- ✅ referral link carried through: referral_id=harbor-hotel, utm=outreach/email/q1-concierge, landing=/partnerships?ref=harbor-hotel&utm_source=outreach&utm_medium=email&utm_campaign=q1-concierge, source=link#partnership

## Browser compatibility

- ✅ chromium: all 7 pages load, sample-day prefill works, gallery lightbox works, script errors=[]
- ✅ firefox: all 7 pages load, sample-day prefill works, gallery lightbox works, script errors=[]
- ✅ webkit: all 7 pages load, sample-day prefill works, gallery lightbox works, script errors=[]

## Redirects

- ✅ 28 old WordPress URLs return 301 to a live page

## Backend (Apps Script logic, Node harness with mocked Google services)

- ✅ 25 of 25: delivery to hello@ with Reply-To, `[LRK Inquiry]` subject, JSON block parses with all V2 keys plus V3 additions, optional phone, duplicate `submission_id` delivered once, honeypot, too-fast and link-spam submissions dropped, invalid email or type rejected, guest count required for experiences and events, organization and title required for partnerships, malformed body rejected, header-injection newlines stripped, per-email (3/hour) and global (20/minute) limits, Gmail failure returns `ok:false`, Turnstile pass and fail, `TO_EMAIL` override.

## Color contrast (WCAG AA requires 4.5:1 for body text)

| Pairing | Ratio |
|---|---|
| Deep Slate text on Warm White | 9.32:1 |
| Deep Slate text on soft-blue band | 8.36:1 |
| Secondary text on Warm White | 5.72:1 |
| Secondary text on soft-blue band | 5.14:1 |
| Warm White on Deep Slate (buttons, footer, bands) | 9.32:1 |
| Footer secondary text on Deep Slate | 7.17:1 |
| Weathered Oak on Warm White | 2.33:1, used only for hairlines and decorative marks, never text |

## Production readiness checks

- ✅ Canonical URLs match deployed clean URLs (`https://littleraccoonkey.com/the-island`, …), and internal links use the same form.
- ✅ Structured data parses on every page: TouristAttraction + LocalBusiness, BreadcrumbList, ItemList (experiences), Service (events), ContactPage and FAQPage (verified answers only), ImageGallery.
- ✅ `sitemap.xml` and `robots.txt` exist in production. Staging and preview are `noindex` by meta tag, `X-Robots-Tag` header and `robots.txt Disallow: /`.
- ✅ No third-party requests on page load: fonts are self-hosted, and GA4 or Turnstile load only when configured. Verified with a test GA4 ID that `gtag.js` loads and `config` is sent.
- ✅ All historical prices removed from the source and output HTML (searched for "$" in experience data and pages).
- ✅ Dark mode disabled (`color-scheme: light`); every visitor sees the same palette.

## Remaining issues and limits

1. **Live inquiry delivery is not yet proven.** It needs the Apps Script deployed as hello@ and a real test inquiry (`BACKEND_SETUP.md`, step 6). The site stays in labelled preview mode until then.
2. **The island is not marked on the map** until its coordinates are confirmed. No public gazetteer (USGS GNIS, OpenStreetMap) lists Little Raccoon Key, and the sale listing hides the location.
3. **Real devices.** Testing used browser engines at phone, tablet and desktop sizes. Spot-check on a real iPhone and Android phone after staging is deployed.
4. **`.htaccess` redirects** (for the current host) were generated from the same map as `_redirects` but were not run on Apache or LiteSpeed here. Netlify-style redirects were tested.
5. **Turnstile** was tested only in the backend harness. If you turn it on, send one test inquiry from staging.
6. **Hero photo resolution** is 1,553 px wide, which is soft on very large retina screens. This is solved by the higher-resolution originals or aerial shoot in `OWNER_APPROVALS.md` section D.
