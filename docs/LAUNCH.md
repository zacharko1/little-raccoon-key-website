# Production launch instructions

## What is in the package

| Folder | Use |
|---|---|
| `dist/` | **Production** site, prebuilt: clean URLs (`/the-island`), indexable, sitemap, redirects. Vercel rebuilds it on every push. |
| `vercel.json` | Vercel settings: build, clean URLs, 301 redirects, caching and security headers. |
| `build.py` + `content/` + `assets/` | Source. Edit copy or `content/settings.json`, then run `python3 build.py --mode=production` (or `staging` / `preview`). |
| `integrations/apps-script/` | Inquiry backend (`Code.gs`) and its test harness. |
| `deploy/` | Redirect maps (`_redirects` for Netlify, `.htaccess` for the current LiteSpeed host), 404 page. |
| `docs/` | This file, backend setup, owner approvals, QA report, pending FAQ answers, V3 changes. |

Fonts are self-hosted (Ibarra Real Nova and Jost, SIL Open Font License), so the site loads nothing from third parties unless you turn on Google Analytics or Turnstile.

## Recommended hosting: Vercel (Hobby plan is free; use Pro if the site is commercial)

The repository is ready for Vercel. `vercel.json` sets:
- the build: `python3 build.py --vercel`, which falls back to the committed `dist/` if Python is unavailable
- clean URLs (`/the-island`)
- all 29 old WordPress URLs redirected with 301s
- long-term caching for images and fonts
- security headers

**Preview deployments build the staging version automatically:** `noindex` on every page and `robots.txt` set to `Disallow`. Only the production deployment is indexable.

1. **Push the repository to GitHub.**
   - On github.com, create a new **private** repository named `little-raccoon-key-website`. Leave it empty: no README and no .gitignore.
   - Unzip `little-raccoon-key-website-repo.zip` and open a terminal in that folder.
   - Run:
     ```
     git remote add origin https://github.com/<your-account>/little-raccoon-key-website.git
     git push -u origin main
     ```
2. **Import into Vercel.**
   - Go to vercel.com, choose Add New, then Project, and import the repository.
   - Leave Framework Preset as **Other**. Build Command, Output Directory and Install Command are read from `vercel.json`, so there's nothing to change.
   - Click Deploy. You get a production URL like `little-raccoon-key-website.vercel.app`.
3. **Staging.** Every branch or pull request you push gets its own preview URL, which is your staging site and stays out of search engines. Do the backend activation (`docs/BACKEND_SETUP.md`) and the three test inquiries on a preview URL first.
4. **Go live with your domain.**
   - In Vercel, open Project, then Settings, then Domains. Add `littleraccoonkey.com` and `www.littleraccoonkey.com`, and set the apex as primary.
   - At your DNS provider, change **only** the apex A record and the `www` CNAME to the exact values Vercel displays.
   - **Do not touch** MX, SPF/DKIM/DMARC TXT records, `agent.littleraccoonkey.com` or `book.littleraccoonkey.com`. Google Workspace email and the agent dashboard keep working as they are.
   - Vercel issues HTTPS automatically.
5. **Edits after launch.** Change files, commit and push. Vercel rebuilds automatically: pushes to `main` go to production, and other branches become preview (staging) deployments.

## Alternative hosting: Netlify free tier ($0)

1. **Create two Netlify sites.** Go to app.netlify.com, choose Add new site, then Deploy manually.
   - `lrk-staging`: drag in `dist-staging/`. You get a URL like `lrk-staging.netlify.app`. It stays out of search engines.
   - `littleraccoonkey`: drag in `dist/`. Don't attach the domain yet.
2. **Activate the inquiry backend on staging** (`docs/BACKEND_SETUP.md`). Rebuild staging with the endpoint set, redeploy, and send three real test inquiries.
3. **Approve.** Work through `docs/OWNER_APPROVALS.md`. Every item you approve is a settings change plus a rebuild.
4. **Go live.**
   - Rebuild production (`python3 build.py --mode=production`) and drag the new `dist/` onto the production site.
   - In Netlify, under Domain management, add `littleraccoonkey.com` and `www.littleraccoonkey.com`.
   - At your DNS provider, change **only** the apex A record and the `www` CNAME to the values Netlify shows.
   - **Do not touch** MX, SPF/DKIM/DMARC TXT records, `agent.littleraccoonkey.com` or `book.littleraccoonkey.com`. Google Workspace email and the agent dashboard keep working as they are.
   - Netlify issues the HTTPS certificate automatically.
5. **Within an hour of going live:**
   - Visit `/glamping-georgia/` and `/product/glamping/` and confirm they redirect (301) to `/experiences`.
   - Send one real inquiry from the live site and confirm it arrives in hello@.
   - In Google Search Console, verify the domain and submit `https://littleraccoonkey.com/sitemap.xml`.
   - Update the website link and description in your Google Business Profile.

**Alternative, with no DNS change:** take a full backup of the WordPress site, then upload the contents of `dist/`, including the hidden `.htaccess`, to the current host's web root. `.htaccess` provides clean URLs, the 301s, HTTPS and caching.

## Google Analytics 4 (optional, free)

1. Create a GA4 property and a Web data stream for littleraccoonkey.com. Copy the measurement ID (`G-…`).
2. Put it in `assets/config.js` → `gaMeasurementId`, then rebuild and redeploy. While the ID is blank, no analytics script loads and no cookies are set.
3. In GA4, go to Admin, then Events, and mark these as **key events**:

| Event | Fires when | Useful parameters |
|---|---|---|
| `generate_lead` | Any inquiry is confirmed by the server | `inquiry_type`, `referral_id` |
| `inquiry_experience` / `inquiry_event` / `inquiry_partnership` | That type is confirmed | `interests` |
| `brochure_download` | A brochure is downloaded | `brochure` |
| `cta_click` | Any inquiry button is clicked | `cta`, `page` |
| `inquiry_failed` | A submission fails | `reason` |

Leads count only after the backend confirms them, so test or failed submissions never inflate conversions. Add a cookie or consent banner if you later market to visitors in jurisdictions that require one.

## Partner referral links

Give each hospitality partner a link with their code. This works on any page:

```
https://littleraccoonkey.com/?ref=jekyll-club
https://littleraccoonkey.com/private-events?ref=harbor-hotel&utm_source=concierge&utm_medium=referral&utm_campaign=2027-spring
```

The site remembers the code in the visitor's browser. If they inquire later, even after browsing other pages, the email and JSON carry `referral_id`, the UTM tags, the first landing page and the page they inquired from. Codes are plain text: use letters, numbers, dots and hyphens. Nothing about commissions or rates appears anywhere on the site.

## Making changes after launch

- **Copy, experiences, events:** edit `build.py` (the lists near the top), rebuild, redeploy.
- **Owner-controlled content:** edit `content/settings.json`. This covers FAQ answers, capacity, pricing approval, brochures, the map coordinates, testimonials, case studies, press and legal pages. Each item stays unpublished until you mark it verified or approved.
- **Brochures:** put the approved PDF in `assets/docs/` and enter its file name in `settings.json → brochures`. The button appears only if the file exists, so there are no broken links.
