# Staging V3: changes from V2

Architecture, layouts, photography, typography, navigation, headlines and existing functionality are preserved. Everything below is a refinement.

## Visual identity: Southern Coastal Heritage
- New palette throughout the CSS variables, every hard-coded color, overlays, buttons, hover and focus states, the form, the gallery, the map, the theme color and the 404 page:
  - Warm White `#F9F7F2` for backgrounds
  - Deep Slate `#35454B` for type, primary buttons, navigation, footer and editorial bands
  - Weathered Oak `#B5A18B` only for hairlines and small marks
  - Soft Blue `#A8BBC3` for a light secondary band tint (`#E6ECEE`) and map water
- No green and no yellow or beige grounds remain.
- **Dark mode is disabled** (`color-scheme: light`), so every visitor sees the same identity.
- Fonts are unchanged (Ibarra Real Nova and Jost) but now **self-hosted**, which removes the Google Fonts dependency and speeds up first paint.

## Experiences
- All 11 experiences kept. Embedded historical prices are **removed from the code**. Pricing returns only through owner approval in `settings.json`.
- New compact **Signature days** section: A Taste of the Coast, Golden Hour on the Key and Discover the Key. Each is presented as a sample, not a package. "Plan a day like this" opens the form with the matching experiences pre-selected and the sample day recorded in the inquiry.

## Inquire
- Phone is now optional (still validated if entered).
- Guest-count guidance is driven by the approved capacity setting. With no approved number, it states no limit.
- Budget ranges now start at "Under $1,000" and "$1,000 to $2,500"; the larger ranges are kept.
- Partnership inquiries add **title** (required) and **how often you might bring guests**.
- The confirmation message is written for each inquiry type.
- **Attribution** is captured on any landing page and carried into the inquiry: partner `?ref=` codes, all five UTM tags, first landing page, first referrer, and the button that led to the form.
- **Expandable FAQ** ("Questions before you inquire") publishes only the 8 answers built from your stated positioning: inquiry-only, no overnight stays, boat transport, private island, food, customization, families and footwear. The other 12 wait in `docs/FAQ_PENDING_APPROVAL.md`. Verified answers are also published as FAQPage structured data.
- **Preview mode can't be mistaken for production.** While the endpoint is blank, a banner reads "Preview mode… nothing you enter is sent", the button reads "Preview submission (not sent)", and the confirmation says "nothing was sent".
- **Success requires an explicit `{"ok":true}` from the server.** Failures, timeouts, non-JSON responses and sign-in pages show an error with the direct email address. Double submission is blocked.

## Inquiry backend (`integrations/apps-script/Code.gs`)
- Rewritten for production:
  - Server-side validation per inquiry type, with sanitising and header-injection protection.
  - Duplicate suppression by `submission_id`, a per-email limit (3/hour) and a site-wide limit (20/minute).
  - Optional Cloudflare Turnstile, with its secret held in Script Properties.
  - An optional Google Sheet log, a configurable recipient, and clear `ok:false` messages.
- The email format and JSON block are backward compatible; new keys are additions only.
- A Node test harness runs the real script against 25 cases (all pass).
- Step-by-step activation is in `docs/BACKEND_SETUP.md`.

## Partnerships
- New **Ways partners can use the island** section: member oyster roasts, resort sunset excursions, corporate incentive outings, seasonal private dining, wedding weekend gatherings and recurring member events. These are framed as example offerings, not past events.
- Brochure download buttons for partnerships and private events appear only when an approved PDF is present. They track a `brochure_download` event.
- **Partner referral links** (`?ref=code`) are attributed through to the inquiry. No commissions or rates are shown.

## The journey and geography
- The decorative crossing line is replaced with a **regional map drawn from U.S. Census TIGER coastline and water data**. It shows Brunswick, St. Simons Island, Sea Island, Jekyll Island, the Sidney Lanier Bridge, St. Simons Sound and the Atlantic, with positions from OpenStreetMap.
- The Little Raccoon Key marker and departure route are switched off until you confirm coordinates, because the island is not in any public gazetteer. The partner profiles now sit beside the map.

## Accuracy and heritage
- Artifact-hunting language is removed, and visitors are asked to leave cultural material in place.
- Oysters are no longer implied to be harvested from the island's reef.
- Unsupported specifics are removed or softened: the 1525–1892 dates, the 10,000-year-old shell, "rare privet" and "transatlantic flocks". The full list is in `OWNER_APPROVALS.md` section B.

## Social proof (ready, hidden until real)
- Components for testimonials, event case studies and press coverage are fed from `settings.json`. They render nothing until an approved entry exists.

## Production readiness
- **Three build modes:**
  - `production`: clean URLs `/the-island`, canonical tags match, sitemap, indexable.
  - `staging`: the same, but noindex everywhere.
  - `preview`: relative links for review links.
- `robots.txt`, `sitemap.xml`, Netlify `_headers` (long caching for assets, noindex on staging), `_redirects` and `.htaccess` with 28 old WordPress and overnight-stay URLs mapped by 301.
- A privacy notice is **drafted but not published**; it appears only after `privacy_policy_approved: true`. Booking terms are deliberately not drafted.
- GA4 is prepared, with no placeholder ID: `generate_lead`, per-type inquiry events, `brochure_download`, `cta_click` and `inquiry_failed`.
- Footer headings are fixed to the correct heading level, which clears the last accessibility notice.
