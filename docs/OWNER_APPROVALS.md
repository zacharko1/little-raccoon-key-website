# Owner approvals, claims to verify, and materials needed

Nothing in this document is published until you act on it. Most items are a one-line change in `content/settings.json` followed by a rebuild.

## A. Approvals needed before launch

| # | Item | What to do | Where |
|---|---|---|---|
| 1 | **Inquiry backend** | Deploy the Apps Script as hello@ and send three real test inquiries | `docs/BACKEND_SETUP.md` |
| 2 | **Island coordinates for the map** | Drop a pin on the island in Google Maps, copy the lat/long, set `verified: true`. Until then the live map shows the Golden Isles **without** the island marker. | `settings.json → island_location` |
| 3 | **Departure marina** | Name and coordinates of the marina guests leave from. This draws the route on the map and unlocks the departure FAQ. | `settings.json → departure_point` |
| 4 | **Maximum group size** | Approved capacity. The form then states the limit and enforces it. Today it asks for "an approximate number" and states no limit. | `settings.json → capacity.max_guests` |
| 5 | **12 FAQ answers** | Confirm or correct the draft answers. Only the 8 answers built from your own stated positioning are published now. | `docs/FAQ_PENDING_APPROVAL.md` |
| 6 | **Operating partners** | Confirm that Anchor Excursions and Turtle Tides agree to be named, and confirm the roles described (A below). | copy in `build.py` |
| 7 | **Steven or Stephen Williams?** | The brief says "Steven"; the address is stephen@aslusa.com (Anchor Excursions' public contact). Confirm for the agent's introductions. | sales agent |
| 8 | **Privacy notice** | Review the draft with counsel, then set `privacy_policy_approved: true`. A footer link and a `/privacy` page appear. | `content/legal/privacy-policy.html` |
| 9 | **Booking terms** | Not drafted: deposits, cancellations and weather refunds are commercial and legal decisions. Supply approved terms and I will add a `/terms` page. Until then the FAQ only says terms are in each proposal, and that answer is itself pending. | — |
| 10 | **Pricing** | All historical prices ($175 per guest day trip, $450 and $695 charters) are **removed from the website code**, not just hidden. To publish prices, add them under `pricing.items` and set `approved: true`. | `settings.json → pricing` |
| 11 | **Brochures** | Supply approved PDFs for partnerships and private events. Buttons appear automatically once the files exist. | `assets/docs/` + `settings.json → brochures` |
| 12 | **Google Analytics** | Create the GA4 property and paste the ID. No placeholder ID is used. | `assets/config.js` |
| 13 | **Hold-harmless waiver** | The old WordPress waiver form (`/hold-harmless-agreement/`) is not redirected. Decide where waivers live after WordPress is retired, for example a Google Form the agent sends with each confirmation. | — |
| 14 | **book.littleraccoonkey.com** | Left untouched and unlinked. Retire it or keep it. | DNS |

## B. Operational claims on the site that need your confirmation

These come from your previous website, your briefs or your public listing. They are published because they are your own statements, but please confirm each is still accurate. If one is wrong, tell me and I'll correct it everywhere.

| Claim as written | Pages | Note |
|---|---|---|
| "About ten minutes by boat from Jekyll Island" | Home, Island, footer (all pages) | Your website and listing say 10 minutes; jekyllisland.com says a 15-minute ride. |
| "40 Acres. Entirely Yours." / "about forty acres" | Home, Island | Matches your listing (40.00 acres). |
| "The island is reserved for your group alone" / "Wholly private" | Home, Events, Experiences | Confirm exclusivity applies to every booking. The matching FAQ answer is held back until confirmed. |
| "Morning to sunset: daytime experiences and gatherings"; no overnight stays | Home, footer, FAQ | From your positioning. Confirm the latest end time, for rehearsal dinners and sunset events. |
| Anchor Excursions "provide our transportation and narrated crossings" and help coordinate on-island experiences | Home, Island, Partnerships | Confirm the role and wording. |
| Turtle Tides "guides paddling and on-the-water experiences"; "mornings on the water with Turtle Tides" (Wellness) | Home, Island, Experiences | Confirm the role and that wellness paddling is offered. |
| Dolphins commonly seen on the crossing; pelicans; sea turtles on the crossing | Home, Island, Experiences | From your previous site. Sea turtles are an occasional sighting; confirm you are comfortable listing them. |
| Views of St. Simons, Jekyll and Cumberland Islands and the Sidney Lanier Bridge | Home, Island | From your previous site. Depends on the island's exact position. |
| Guale and Timucua peoples harvested these waters; shell middens and mounds on the island; French, Spanish and English exploration | Island, Experiences | **Softened** from the previous site, which said Timucua "inhabited" the island and gave a "1525–1892" history and a "10,000 year old bivalve". The specific dates and age claims were removed. A historian or archaeologist should confirm before anything more specific is published. |
| Shucking lessons, shrimp-peeling lessons, chef-prepared oysters and boils, captain-assisted fishing and cast-netting | Experiences, Home | From the previous site's tour listings. Confirm these are still offered. Note that fishing requires the appropriate Georgia licensing through the charter. |
| Private chef cooking over live fire with local white shrimp, blue crab, Georgia-grown produce and olive oil | Experiences | Based on the previous private-chef menu. Confirm the current chef or caterer. |
| "Uninhabited reef island"; conservation commitment | Home, Island | From your previous site. |
| Phone (512) 200-3124; 1 Harbor Rd, Suite 1, Jekyll Island, GA 31527 | Footer (all pages), structured data | Carried over. Confirm they are current, because Google uses them as business information. |

### Statements removed or rewritten for accuracy in V3
- All language encouraging artifact hunting or collecting ("artifact expedition", "what to do if you find an artifact", "look for artifacts the tides have turned up"). It now reads: *look, photograph and leave everything in place.*
- "Oysters from the reef" became "Oysters by the reef", and "the reef that produced them" became "a living reef". This avoids implying oysters are harvested from the island's reef.
- "Rare trees such as the privet" was removed: privet is common and invasive on the Georgia coast.
- "Transatlantic bird flocks" became "migratory shorebirds on the Atlantic Flyway".
- "Some of the shell here is around ten thousand years old" became "oyster shell laid down over a very long time".
- "Dietary needs accommodated on request" became "dietary needs discussed during planning", pending your confirmation.

## C. Social proof: ready, waiting for real material

The site has finished components for **testimonials** (homepage), **event case studies** (Private Events), and **press coverage** (The Island). Each stays invisible until you add an approved entry to `settings.json`. There are no empty sections and no placeholders. Examples of each entry's format are in the file.

- **Press:** your sale listing says the island was featured in Travel + Leisure, Oprah Daily and Forbes, and the old site carried many press logos. Send the article titles and links you want shown. Only linked, verifiable coverage will be published.
- **Testimonials:** use exact quotes with the guest's written permission, attributed by first name or initials and occasion.
- **Case studies:** use real events only, with the client's permission. One or two well-photographed examples are worth more than many.

## D. Photography and materials needed

Priority order, all from one half-day shoot plus a short drone flight:

1. **Aerial and drone photography of the island.** There is none in your website library or the Little Raccoon Key folders in your Google Drive. This is the single biggest upgrade available, for the homepage hero and for the map.
2. **A real group event in progress:** 12 or more guests, a table set on the shore, a toast. The current library shows only couples and families.
3. **An oyster roast and a Low Country boil being served:** hands, steam, the spread on the table.
4. **Guests aboard the boat during the crossing,** ideally with Anchor Excursions branding.
5. **Wildlife:** dolphins in the channel, pelicans, shorebirds. There are no wildlife photos in the library today.
6. **Sunset with guests** on the shell beach, for Golden Hour on the Key.
7. **Logos** for Anchor Excursions and Turtle Tides, if they approve being shown.
8. **Approved partnership and private events brochures** as PDFs.
9. **Higher-resolution originals.** Your Drive has 2024 photographer folders ("Brooke Roberts" and "Anna Freeman and Del Sur"). The "Anna Freeman and Del Sur" folder holds full-size versions of photos the site currently uses at 1,500 to 1,700 px, and "Brooke Roberts" appears to be from a related shoot on the island. Most files are over the 10 MB limit of the Drive connection, so please export the website selects at about 2,400 px wide and I'll swap them in.
