/**
 * Little Raccoon Key — website inquiry relay (Google Apps Script, $0).
 * Full setup: docs/BACKEND_SETUP.md
 *
 * Deploy from the hello@littleraccoonkey.com Google Workspace account as a Web app:
 *   Execute as: Me   |   Who has access: Anyone
 * Optional Script Properties (Project Settings > Script properties; never put these in website code):
 *   TO_EMAIL          recipient (default hello@littleraccoonkey.com)
 *   SHEET_ID          Google Sheet ID to log every inquiry (optional)
 *   TURNSTILE_SECRET  Cloudflare Turnstile secret key (optional; enables bot verification)
 *
 * Contract with the website (assets/site.js):
 *   POST body: JSON (sent as text/plain to avoid a CORS preflight)
 *   Response:  {"ok":true,"id":"<submission_id>"}  on delivery
 *              {"ok":false,"error":"<message for the visitor>"}  otherwise
 * The website shows a confirmation ONLY when it receives ok:true.
 *
 * Email contract with the sales agent / dashboard (unchanged from V2, fields only added):
 *   Subject:  [LRK Inquiry] <type label> | <name> | <organization?> | <date?>
 *   Reply-To: the visitor's email
 *   Body ends with a JSON block between "--- LRK-INQUIRY-JSON ---" and "--- END ---"
 */
const DEFAULT_TO = 'hello@littleraccoonkey.com';
const LABEL = 'Website inquiries';
const MIN_SECONDS = 3;               // faster than a person can complete the form
const MAX_PER_EMAIL_PER_HOUR = 3;
const MAX_PER_MINUTE_GLOBAL = 20;
const TYPES = { experience: 'Plan Your Experience', event: 'Inquire About an Event', partnership: 'Explore a Partnership' };

function doPost(e) {
  try {
    let p;
    try { p = JSON.parse((e && e.postData && e.postData.contents) || ''); } catch (x) { return err_('We could not read your inquiry. Please try again.'); }
    if (!p || typeof p !== 'object') return err_('We could not read your inquiry. Please try again.');

    // ---- spam protection (silently accepted, never delivered) ----
    if (p._hp) return ok_(p.submission_id);
    if (!p._started || (Date.now() - Number(p._started)) < MIN_SECONDS * 1000) return ok_(p.submission_id);

    const props = PropertiesService.getScriptProperties();
    const secret = props.getProperty('TURNSTILE_SECRET');
    if (secret) {
      const r = UrlFetchApp.fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', {
        method: 'post', payload: { secret: secret, response: String(p._ts_token || '') }, muteHttpExceptions: true });
      let v = {}; try { v = JSON.parse(r.getContentText()); } catch (x) {}
      if (!v.success) return err_('Please complete the verification check and try again.');
    }

    const cache = CacheService.getScriptCache();
    const minuteKey = 'g_' + Math.floor(Date.now() / 60000);
    const g = Number(cache.get(minuteKey) || 0);
    if (g >= MAX_PER_MINUTE_GLOBAL) return err_('We are receiving a lot of inquiries right now. Please try again in a few minutes.');
    cache.put(minuteKey, String(g + 1), 120);

    // ---- validation and sanitising ----
    const s = (v, max) => String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '').slice(0, max || 300).trim();
    const one = (v, max) => s(v, max).replace(/[\r\n]+/g, ' ');           // single-line fields (also protects the subject)
    const type = one(p.inquiry_type, 20);
    if (!TYPES[type]) return err_('Please choose what you would like to plan.');
    const email = one(p.email, 160).toLowerCase();
    if (!/^[^\s@<>"]+@[^\s@<>"]+\.[^\s@<>"]{2,}$/.test(email)) return err_('Please enter a valid email address.');
    const d = {
      inquiry_type: type, inquiry_label: TYPES[type],
      first_name: one(p.first_name, 80), last_name: one(p.last_name, 80), email: email, phone: one(p.phone, 40),
      organization: one(p.organization, 120), job_title: one(p.job_title, 100),
      partner_category: one(p.partner_category, 80), partner_frequency: one(p.partner_frequency, 60),
      interests: (Array.isArray(p.interests) ? p.interests : []).slice(0, 30).map(x => one(x, 80)).filter(Boolean),
      itinerary: one(p.itinerary, 80),
      preferred_date: /^\d{4}-\d{2}-\d{2}$/.test(String(p.preferred_date || '')) ? String(p.preferred_date) : '',
      date_flexibility: one(p.date_flexibility, 60),
      guest_count: /^\d{1,4}$/.test(String(p.guest_count || '').trim()) ? String(p.guest_count).trim() : '',
      budget: one(p.budget, 40), details: s(p.details, 4000), heard_about: one(p.heard_about, 80),
      referral_id: one(p.referral_id, 60).replace(/[^\w.-]/g, ''),
      utm_source: one(p.utm_source, 100), utm_medium: one(p.utm_medium, 100), utm_campaign: one(p.utm_campaign, 100),
      utm_term: one(p.utm_term, 100), utm_content: one(p.utm_content, 100),
      landing_page: one(p.landing_page, 300), first_referrer: one(p.first_referrer, 300),
      inquiry_source: one(p.inquiry_source, 120), source_page: one(p.source_page, 300),
      submission_id: one(p.submission_id, 64).replace(/[^\w-]/g, ''),
      received_at: new Date().toISOString(),
    };
    if (!d.first_name || !d.last_name) return err_('Please add your first and last name.');
    if (d.phone && d.phone.replace(/\D/g, '').length < 7) return err_('Please check the phone number, including area code.');
    if (type === 'partnership' && (!d.organization || !d.job_title)) return err_('Please add your organization and title.');
    if (type !== 'partnership' && !d.guest_count) return err_('Please give an approximate number of guests.');
    if ((d.details.match(/https?:\/\//g) || []).length > 2) return ok_(d.submission_id);   // link spam

    // ---- duplicate and rate protection ----
    const lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      if (d.submission_id && cache.get('sub_' + d.submission_id)) return ok_(d.submission_id);   // already delivered
      const key = 'rl_' + Utilities.base64EncodeWebSafe(email).slice(0, 200);
      const n = Number(cache.get(key) || 0);
      if (n >= MAX_PER_EMAIL_PER_HOUR) return err_('We already have several inquiries from this address. We will be in touch shortly.');

      const to = props.getProperty('TO_EMAIL') || DEFAULT_TO;
      const name = d.first_name + ' ' + d.last_name;
      const subject = ('[LRK Inquiry] ' + d.inquiry_label + ' | ' + name + (d.organization ? ' | ' + d.organization : '') +
        (d.preferred_date ? ' | ' + d.preferred_date : '')).slice(0, 240);
      const partner = type === 'partnership';
      const body = [
        'Inquiry type:      ' + d.inquiry_label,
        'Name:              ' + name,
        'Email:             ' + d.email,
        'Phone:             ' + (d.phone || '—'),
        'Organization:      ' + (d.organization || '—') + (d.partner_category ? ' (' + d.partner_category + ')' : ''),
        partner ? 'Title:             ' + (d.job_title || '—') : null,
        partner ? 'Frequency:         ' + (d.partner_frequency || '—') : null,
        'Interests:         ' + (d.interests.join('; ') || '—'),
        d.itinerary ? 'Sample day:        ' + d.itinerary : null,
        partner ? null : 'Preferred date:    ' + (d.preferred_date || 'Not set') + ' (' + (d.date_flexibility || 'flexibility not stated') + ')',
        partner ? null : 'Guest count:       ' + (d.guest_count || '—'),
        partner ? null : 'Budget:            ' + (d.budget || 'Not shared'),
        'Heard about us:    ' + (d.heard_about || '—'),
        'Referral:          ' + (d.referral_id || '—'),
        'Campaign:          ' + ([d.utm_source, d.utm_medium, d.utm_campaign].filter(Boolean).join(' / ') || '—'),
        'Source:            ' + (d.inquiry_source || '—'),
        '', 'Details:', d.details || '—', '',
        '--- LRK-INQUIRY-JSON ---', JSON.stringify(d, null, 2), '--- END ---',
      ].filter(x => x !== null).join('\n');

      GmailApp.sendEmail(to, subject, body, { replyTo: d.email, name: 'Little Raccoon Key Website' });
      cache.put('sub_' + (d.submission_id || Utilities.getUuid()), '1', 21600);
      cache.put(key, String(n + 1), 3600);

      try { // label the thread (best effort)
        Utilities.sleep(1200);
        const t = GmailApp.search('subject:"' + subject.replace(/"/g, '') + '" newer_than:1d', 0, 1)[0];
        if (t) t.addLabel(GmailApp.getUserLabelByName(LABEL) || GmailApp.createLabel(LABEL));
      } catch (x) {}

      const sheetId = props.getProperty('SHEET_ID');
      if (sheetId) {
        try {
          const sh = SpreadsheetApp.openById(sheetId).getSheets()[0];
          const cols = Object.keys(d);
          if (sh.getLastRow() === 0) sh.appendRow(cols);
          sh.appendRow(cols.map(k => Array.isArray(d[k]) ? d[k].join('; ') : d[k]));
        } catch (x) { console.error('Sheet log failed', x); }
      }
    } finally { lock.releaseLock(); }
    return ok_(d.submission_id);
  } catch (x) {
    console.error(x);
    return err_('Your inquiry could not be sent just now. Please try again in a moment.');
  }
}

function doGet() { return ContentService.createTextOutput('Little Raccoon Key inquiry endpoint is running.'); }
function ok_(id) { return json_({ ok: true, id: id || '' }); }
function err_(m) { return json_({ ok: false, error: m }); }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

/** Run once from the editor (as hello@) to approve permissions and confirm delivery. */
function testInquiry() {
  const r = doPost({ postData: { contents: JSON.stringify({
    inquiry_type: 'experience', first_name: 'Test', last_name: 'Guest', email: DEFAULT_TO, phone: '',
    interests: ['Sunset experiences'], guest_count: '8', details: 'Test inquiry from the Apps Script editor. Safe to archive.',
    submission_id: 'editor-test-' + Date.now(), _started: Date.now() - 10000 }) } });
  Logger.log(r.getContent());
}
