# Inquiry backend: setup and activation

**Current status: email handoff.** Until the Apps Script below is connected, submitting the form opens the visitor's own email app with the complete inquiry pre-written and addressed to hello@littleraccoonkey.com: the same `[LRK Inquiry]` subject, the summary, and the JSON block (dropped only if a very long inquiry would exceed email-link limits). The visitor presses Send, and the inquiry arrives from their own address. This works for anyone with an email app on their device; the confirmation page also offers **Copy my inquiry** for anyone without one.

**After the steps below,** inquiries are delivered directly by Google with no email app needed. This is more reliable and is the recommended setup. Do not consider direct delivery live until a real test inquiry arrives in hello@.

## How it works

```
Visitor's browser ──POST JSON──▶ Google Apps Script web app (runs as hello@) ──Gmail──▶ hello@littleraccoonkey.com
        ▲                                   │                                              │
        └──── {"ok":true} or {"ok":false,"error":"…"} ◀┘                          sales agent reads, replies to Reply-To
```

- Cost: $0. It runs inside your existing Google Workspace and uses no other vendor. Your MX and email settings stay as they are.
- Credentials: none in the website. The website only knows the public web-app URL. Optional secrets, such as the Turnstile secret key, live in Apps Script **Script properties**, which are never sent to browsers.
- The website shows the confirmation **only** when the script replies `{"ok":true}`. Anything else counts as a failure: an error, a timeout, a non-JSON page, or a Google sign-in page. In that case the visitor sees a clear message and the direct email address.

## One-time setup (about 20 minutes)

1. **Sign in as hello@littleraccoonkey.com.** The script sends mail as whichever account deploys it, so use the inbox the agent watches.
2. **Create the project.** Go to <https://script.google.com>, choose **New project**, and name it `LRK Website Inquiries`. Delete the sample code, paste in the full contents of `integrations/apps-script/Code.gs`, and save.
3. **Approve and test inside Google.** Choose `testInquiry` in the function menu and click **Run**. Approve the permissions it asks for: send email as you, manage labels, and use the cache. An email titled `[LRK Inquiry] Plan Your Experience | Test Guest` should arrive in hello@ within a minute. **Do not continue until it does.**
4. **Deploy.** Choose **Deploy → New deployment**, click the gear, and choose **Web app**.
   - Description: `v1`
   - Execute as: **Me (hello@littleraccoonkey.com)**
   - Who has access: **Anyone**. This is required so website visitors can submit without a Google account. It does *not* give anyone access to your mailbox.
   - Click **Deploy**, then copy the **Web app URL**. It ends in `/exec`.
5. **Connect the website.** Open `assets/config.js`, paste the URL into `inquiryEndpoint: '…'`, save, rebuild (`python3 build.py --mode=staging`) and deploy to staging.
6. **Send one real inquiry from the staging site** for each type (experience, event, partnership). Confirm three things:
   - The banner is gone, and the button reads "Send inquiry".
   - Each inquiry arrives in hello@ with a subject starting `[LRK Inquiry]`, Reply-To set to the address you typed, and a JSON block at the end.
   - The agent picks it up and creates the dashboard opportunity.
7. Only then promote to production (see `LAUNCH.md`).

### Optional settings (Project Settings → Script properties)

| Property | Purpose |
|---|---|
| `TO_EMAIL` | Send somewhere other than hello@ (for example, a test address during setup). |
| `SHEET_ID` | ID of a Google Sheet to log every inquiry as a row. This is a free backup and a simple report. |
| `TURNSTILE_SECRET` | Turns on Cloudflare Turnstile bot verification (free). Also put the matching **site key** in `assets/config.js` → `turnstileSiteKey`. Add it only if spam gets through the built-in protections. |

### Updating the script later
Edit the code, then go to **Deploy → Manage deployments → Edit (pencil) → Version: New version → Deploy**. The URL stays the same. (**New deployment** would create a new URL.)

## Protections built in

| Protection | How |
|---|---|
| Server validation | The inquiry type must be one of three; email format is checked; names are required; phone is optional but checked if given; guest count is required (whole number) for experiences and events; organization and title are required for partnerships; the date must be in YYYY-MM-DD format. |
| Sanitising | Every field is length-capped and stripped of control characters. Single-line fields have line breaks removed, which also protects the subject line from header injection. |
| Spam | A hidden honeypot field, a minimum completion time, and a link-count filter. Spam is accepted quietly but never delivered. Turnstile is optional. |
| Rate limits | 3 inquiries per email address per hour, and 20 per minute across the whole site. |
| Duplicates | The browser blocks a second click while sending, and each form fill carries a `submission_id`. The script delivers each ID once, even if the request is retried. |
| Failure handling | A Gmail or quota error returns `ok:false`. The visitor is told to retry or email directly, and the site never shows false success. |

Gmail quota on Google Workspace is about 1,500 recipients per day, far above the expected volume.

## Email format (for the sales agent and dashboard)

- **Subject:** `[LRK Inquiry] <Plan Your Experience | Inquire About an Event | Explore a Partnership> | <First Last> | <Organization, if any> | <YYYY-MM-DD, if any>`
- **Reply-To:** the visitor's email. Replies from you or the agent go straight to them.
- **Body:** a readable summary, then a JSON block between `--- LRK-INQUIRY-JSON ---` and `--- END ---`.

JSON keys (V2 keys unchanged; V3 keys are **additions only**, so existing parsers keep working):

```
inquiry_type, inquiry_label, first_name, last_name, email, phone, organization, partner_category,
interests[], preferred_date, date_flexibility, guest_count, budget, details, heard_about, source_page, received_at
V3 additions: job_title, partner_frequency, itinerary, referral_id, utm_source, utm_medium, utm_campaign,
utm_term, utm_content, landing_page, first_referrer, inquiry_source, submission_id
```

**One rule for the agent:** treat emails to hello@ whose subject starts with `[LRK Inquiry]` as new website leads, parse the JSON block, reply to the Reply-To address, and use `referral_id` to credit the hospitality partner.

## Verifying it locally (already done)

`integrations/apps-script/test/harness.js` runs the real `Code.gs` under Node with Google's services mocked: `node integrations/apps-script/test/harness.js`. It covers 25 cases, including delivery, the JSON contract, duplicates, spam, validation, rate limits, Gmail failure and Turnstile. All 25 pass. This proves the logic; only step 6 above proves live delivery.
