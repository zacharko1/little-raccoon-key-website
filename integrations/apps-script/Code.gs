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

      // Plain-text part keeps the exact V2/V3 format (summary + JSON block) for the sales agent and dashboard.
      // The HTML part is what people see; the JSON is also attached as a file. Raw JSON is never shown in the HTML.
      const attachment = Utilities.newBlob(JSON.stringify(d, null, 2), 'application/json', 'lrk-inquiry-' + (d.submission_id || 'inquiry') + '.json');
      GmailApp.sendEmail(to, subject, body, {
        htmlBody: renderInquiryEmail_(d), replyTo: d.email, name: 'Little Raccoon Key Website', attachments: [attachment] });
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

// ===================================================================================
// Branded HTML notification (Southern Coastal Heritage). Table layout and inline styles
// for Gmail, Outlook (including Windows desktop) and mobile mail apps.
// ===================================================================================
const BRAND = { slate: '#35454B', white: '#F9F7F2', oak: '#B5A18B', blue: '#A8BBC3', tint: '#EEF2F3', paper: '#FFFFFF',
  muted: '#5E6B70', rule: '#E4E0D8', logo: 'https://www.littleraccoonkey.com/assets/img/logo-light.png', site: 'https://www.littleraccoonkey.com' };
const SERIF = "Georgia, 'Times New Roman', Times, serif";
const SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif";
const MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
const DAYS = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];

function esc_(v) { return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
function niceDate_(iso) {                       // 2026-12-16 -> Wednesday, December 16, 2026 (no time-zone drift)
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || ''); if (!m) return '';
  const dt = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
  return DAYS[dt.getUTCDay()] + ', ' + MONTHS[dt.getUTCMonth()] + ' ' + dt.getUTCDate() + ', ' + dt.getUTCFullYear();
}
function received_(isoStamp) {
  try { return Utilities.formatDate(new Date(isoStamp), 'America/New_York', "EEEE, MMMM d, yyyy 'at' h:mm a z"); } catch (x) { return isoStamp; }
}
function row_(label, valueHtml) {               // one labelled field; callers pass '' to hide it
  if (!valueHtml) return '';
  return '<tr><td style="padding:0 0 16px 0;">' +
    '<div style="font-family:' + SANS + ';font-size:12px;line-height:16px;letter-spacing:0.4px;color:' + BRAND.muted + ';margin:0 0 3px 0;">' + esc_(label) + '</div>' +
    '<div style="font-family:' + SANS + ';font-size:16px;line-height:24px;color:' + BRAND.slate + ';">' + valueHtml + '</div></td></tr>';
}
function section_(title, rowsHtml) {            // hidden entirely when every field is empty
  if (!rowsHtml) return '';
  return '<tr><td style="padding:28px 40px 4px 40px;" class="px">' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">' +
    '<tr><td style="padding:0 0 4px 0;font-family:' + SERIF + ';font-size:20px;line-height:26px;color:' + BRAND.slate + ';">' + esc_(title) + '</td></tr>' +
    '<tr><td style="padding:0 0 18px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="36" height="1" style="width:36px;height:1px;line-height:1px;font-size:1px;background:' + BRAND.oak + ';">&nbsp;</td></tr></table></td></tr>' +
    rowsHtml + '</table></td></tr>';
}
function list_(items) { return (items || []).length ? items.map(esc_).join('<br>') : ''; }

function renderInquiryEmail_(d) {
  const type = d.inquiry_type;
  const partner = type === 'partnership';
  const first = d.first_name || 'the guest';
  const fullName = (d.first_name + ' ' + d.last_name).trim();
  const kind = { experience: 'Experience inquiry', event: 'Private event inquiry', partnership: 'Partnership inquiry' }[type];
  const headline = partner ? 'Partnership inquiry from ' + (d.organization || fullName)
    : type === 'event' ? 'Private event inquiry from ' + fullName : 'Experience inquiry from ' + fullName;
  const date = niceDate_(d.preferred_date);
  const dateLine = date ? esc_(date) + (d.date_flexibility ? '<br><span style="color:' + BRAND.muted + ';font-size:14px;">' + esc_(d.date_flexibility) + '</span>' : '') : '';
  const guests = d.guest_count ? esc_(d.guest_count) + (d.guest_count === '1' ? ' guest' : ' guests') : '';
  const replySubject = 'Your Little Raccoon Key inquiry';
  const replyHref = 'mailto:' + encodeURIComponent(d.email).replace(/%40/g, '@') + '?subject=' + encodeURIComponent(replySubject);
  const telHref = d.phone ? 'tel:' + d.phone.replace(/[^\d+]/g, '') : '';

  // Summary line under the headline: the facts the concierge needs at a glance
  const glance = [partner ? d.partner_category : (type === 'event' && d.interests.length ? d.interests[0] : ''),
    guests, date ? date.replace(/^\w+, /, '') : '', d.budget].filter(Boolean).map(esc_).join('&nbsp;&nbsp;|&nbsp;&nbsp;');
  const preheader = [fullName, kind, d.guest_count ? d.guest_count + ' guests' : '', date].filter(Boolean).join(' · ');

  const contactRows = row_('Name', esc_(fullName)) +
    (partner ? row_('Title', esc_(d.job_title)) : '') +
    row_('Organization', esc_(d.organization)) +
    (partner ? row_('Type of organization', esc_(d.partner_category)) : '') +
    row_('Email', '<a href="mailto:' + esc_(d.email) + '" style="color:' + BRAND.slate + ';text-decoration:underline;">' + esc_(d.email) + '</a>') +
    row_('Phone', d.phone ? '<a href="' + esc_(telHref) + '" style="color:' + BRAND.slate + ';text-decoration:underline;">' + esc_(d.phone) + '</a>' : '');

  let detailsTitle, detailRows;
  if (type === 'experience') {
    detailsTitle = 'Experience Details';
    detailRows = row_('Experiences of interest', list_(d.interests)) + row_('Sample day', esc_(d.itinerary)) +
      row_('Preferred date', dateLine) + row_('Group size', guests) + row_('Estimated budget', esc_(d.budget));
  } else if (type === 'event') {
    detailsTitle = 'Event Details';
    detailRows = row_('Occasion', list_(d.interests)) + row_('Preferred date', dateLine) +
      row_('Guest count', guests) + row_('Estimated budget', esc_(d.budget));
  } else {
    detailsTitle = 'Partnership Details';
    detailRows = row_('Interested in', list_(d.interests)) + row_('How often they might bring guests', esc_(d.partner_frequency));
  }

  const message = d.details ? '<tr><td style="padding:28px 40px 4px 40px;" class="px">' +
    '<div style="font-family:' + SERIF + ';font-size:20px;line-height:26px;color:' + BRAND.slate + ';margin:0 0 4px 0;">' + (partner ? 'Their Message' : 'Guest Message') + '</div>' +
    '<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="36" height="1" style="width:36px;height:1px;line-height:1px;font-size:1px;background:' + BRAND.oak + ';">&nbsp;</td></tr></table>' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top:18px;"><tr>' +
    '<td width="3" style="width:3px;background:' + BRAND.oak + ';font-size:1px;line-height:1px;">&nbsp;</td>' +
    '<td style="background:' + BRAND.tint + ';padding:18px 22px;font-family:' + SERIF + ';font-size:17px;line-height:27px;color:' + BRAND.slate + ';">' +
    esc_(d.details).replace(/\r?\n/g, '<br>') + '</td></tr></table></td></tr>' : '';

  const hasSource = d.referral_id || d.utm_source || d.utm_campaign || d.heard_about;
  const campaign = [d.utm_source, d.utm_medium, d.utm_campaign].filter(Boolean).map(esc_).join(' / ');
  const sourceRows = hasSource ? (row_('Referring partner', d.referral_id ? '<strong>' + esc_(d.referral_id) + '</strong>' : '') +
    row_('Campaign', campaign) + row_('Campaign detail', [d.utm_term, d.utm_content].filter(Boolean).map(esc_).join(' / ')) +
    row_('How they heard about us', esc_(d.heard_about)) + row_('First page visited', esc_(d.landing_page))) : '';

  const button = function (href, label, primary) {
    const bg = primary ? BRAND.slate : BRAND.paper, fg = primary ? BRAND.white : BRAND.slate;
    return '<!--[if mso]><v:roundrect xmlns:v="urn:schemas-microsoft-com:vml" xmlns:w="urn:schemas-microsoft-com:office:word" href="' + esc_(href) + '" style="height:48px;v-text-anchor:middle;width:' + (primary ? 240 : 190) + 'px;" arcsize="50%" strokecolor="' + BRAND.slate + '" fillcolor="' + bg + '"><w:anchorlock/><center style="color:' + fg + ';font-family:Arial,sans-serif;font-size:15px;font-weight:bold;">' + esc_(label) + '</center></v:roundrect><![endif]-->' +
      '<!--[if !mso]><!-- --><a href="' + esc_(href) + '" style="display:inline-block;background:' + bg + ';color:' + fg + ';border:1px solid ' + BRAND.slate + ';border-radius:999px;font-family:' + SANS + ';font-size:15px;font-weight:bold;line-height:48px;padding:0 28px;white-space:nowrap;text-decoration:none;mso-hide:all;">' + esc_(label) + '</a><!--<![endif]-->';
  };
  const actions = '<tr><td style="padding:26px 40px 6px 40px;" class="px"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>' +
    '<td class="btn" style="padding:0 12px 10px 0;">' + button(replyHref, 'Reply to ' + first, true) + '</td>' +
    (telHref ? '<td class="btn" style="padding:0 0 10px 0;">' + button(telHref, 'Call ' + first, false) + '</td>' : '') +
    '</tr></table></td></tr>';

  return '<!DOCTYPE html><html lang="en" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office"><head>' +
    '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting">' +
    '<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light"><title>' + esc_(headline) + '</title>' +
    '<!--[if mso]><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml><![endif]-->' +
    '<style>@media only screen and (max-width:620px){.px{padding-left:24px!important;padding-right:24px!important}.h1{font-size:24px!important;line-height:30px!important}.btn{display:block!important;padding:0 0 10px 0!important}}</style>' +
    '</head><body style="margin:0;padding:0;background:' + BRAND.white + ';-webkit-text-size-adjust:100%;">' +
    '<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:' + BRAND.white + ';">' + esc_(preheader) + '&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;</div>' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="' + BRAND.white + '" style="background:' + BRAND.white + ';"><tr><td align="center" style="padding:28px 12px 40px 12px;">' +
    '<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;background:' + BRAND.paper + ';border:1px solid ' + BRAND.rule + ';">' +
    // header band
    '<tr><td bgcolor="' + BRAND.slate + '" style="background:' + BRAND.slate + ';padding:26px 40px 24px 40px;" class="px">' +
    '<a href="' + BRAND.site + '" style="text-decoration:none;"><img src="' + BRAND.logo + '" width="200" height="42" alt="Little Raccoon Key" style="display:block;border:0;width:200px;height:auto;max-width:200px;color:' + BRAND.white + ';font-family:' + SERIF + ';font-size:20px;"></a></td></tr>' +
    '<tr><td height="3" style="height:3px;line-height:3px;font-size:3px;background:' + BRAND.oak + ';">&nbsp;</td></tr>' +
    // title
    '<tr><td style="padding:34px 40px 0 40px;" class="px">' +
    '<div style="font-family:' + SERIF + ';font-style:italic;font-size:16px;line-height:22px;color:' + BRAND.muted + ';margin:0 0 8px 0;">New Website Inquiry</div>' +
    '<div class="h1" style="font-family:' + SERIF + ';font-size:28px;line-height:34px;color:' + BRAND.slate + ';margin:0 0 10px 0;">' + esc_(headline) + '</div>' +
    (glance ? '<div style="font-family:' + SANS + ';font-size:15px;line-height:22px;color:' + BRAND.slate + ';margin:0 0 6px 0;">' + glance + '</div>' : '') +
    '<div style="font-family:' + SANS + ';font-size:13px;line-height:20px;color:' + BRAND.muted + ';">Received ' + esc_(received_(d.received_at)) + '</div></td></tr>' +
    actions +
    '<tr><td style="padding:12px 40px 0 40px;" class="px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td height="1" style="height:1px;line-height:1px;font-size:1px;background:' + BRAND.rule + ';">&nbsp;</td></tr></table></td></tr>' +
    section_(partner ? 'Contact Information' : 'Guest Information', contactRows) +
    section_(detailsTitle, detailRows) +
    message +
    section_('Lead Source', sourceRows) +
    // footer
    '<tr><td style="padding:30px 40px 34px 40px;" class="px">' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td height="1" style="height:1px;line-height:1px;font-size:1px;background:' + BRAND.rule + ';">&nbsp;</td></tr></table>' +
    '<div style="font-family:' + SANS + ';font-size:13px;line-height:20px;color:' + BRAND.muted + ';padding-top:18px;">Replying to this email writes to ' + esc_(fullName) + ' at ' + esc_(d.email) + '.</div>' +
    '<div style="font-family:' + SANS + ';font-size:12px;line-height:18px;color:' + BRAND.muted + ';padding-top:6px;">Submitted at littleraccoonkey.com' + (d.submission_id ? '&nbsp;&nbsp;|&nbsp;&nbsp;Reference ' + esc_(d.submission_id) : '') + '</div>' +
    '</td></tr></table>' +
    '<!--[if mso]></td></tr></table><![endif]-->' +
    '</td></tr></table></body></html>';
}

/** Sends one sample of each inquiry type to the recipient, to review the email design. Samples are marked safe to archive. */
function sendSampleEmails() {
  const now = Date.now();
  const samples = [
    { inquiry_type: 'experience', first_name: 'Eleanor', last_name: 'Whitaker (Sample)', email: 'eleanor.sample@example.com', phone: '(912) 555-0148',
      interests: ['Private island day trips', 'Oyster reef roasts', 'Private chef experiences'], itinerary: 'A Taste of the Coast',
      preferred_date: '2027-04-17', date_flexibility: 'Flexible by a few days', guest_count: '12', budget: '$5,000 to $10,000',
      details: 'We are celebrating my parents’ fortieth anniversary and would love an afternoon on the island with the whole family. Two guests use wheelchairs on land, so please let us know what is possible.\n\nSAMPLE – design review, safe to archive.',
      heard_about: 'Hotel or concierge', referral_id: 'jekyll-island-club', utm_source: 'concierge', utm_medium: 'referral', utm_campaign: 'spring-2027' },
    { inquiry_type: 'event', first_name: 'Marcus', last_name: 'Hale (Sample)', email: 'marcus.sample@example.com', phone: '', organization: 'Hale & Partners',
      interests: ['Corporate retreats and team outings'], preferred_date: '2027-05-06', date_flexibility: 'Fixed date', guest_count: '36', budget: '$10,000 to $25,000',
      details: 'Leadership offsite for our senior team. We would like a working morning, an oyster roast lunch and to be back on the mainland by 4 p.m.\n\nSAMPLE – design review, safe to archive.',
      heard_about: 'Search engine' },
    { inquiry_type: 'partnership', first_name: 'Sophia', last_name: 'Reyes (Sample)', email: 'sophia.sample@example.com', phone: '(912) 555-0190',
      organization: 'Harbor Hotel Golden Isles', job_title: 'Director of Guest Experiences', partner_category: 'Luxury hotel or resort',
      partner_frequency: 'Monthly', interests: ['Refer hotel or resort guests', 'Offer experiences through our concierge desk'],
      details: 'We are building our spring guest programming and would like to offer a sunset island experience to suite guests.\n\nSAMPLE – design review, safe to archive.',
      referral_id: 'harbor-hotel', utm_source: 'outreach', utm_medium: 'email', utm_campaign: 'q1-concierge' },
  ];
  samples.forEach(function (s, i) {
    s.submission_id = 'sample-' + s.inquiry_type + '-' + now; s._started = now - 60000; s.inquiry_source = 'sample';
    s.landing_page = s.referral_id ? '/?ref=' + s.referral_id : '';
    const r = JSON.parse(doPost({ postData: { contents: JSON.stringify(s) } }).getContent());
    Logger.log(s.inquiry_type + ': ' + JSON.stringify(r));
  });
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
