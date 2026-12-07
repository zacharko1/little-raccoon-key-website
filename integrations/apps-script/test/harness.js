// Runs Code.gs under Node with mocked Google services. Usage: node harness.js
const fs = require('fs'), vm = require('vm'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, '..', 'Code.gs'), 'utf8');
function makeEnv(opts = {}) {
  const sent = [], cache = new Map(), props = Object.assign({}, opts.props);
  const ctx = {
    console, Date, JSON, Math, String, Number, Array, Object, RegExp,
    GmailApp: { sendEmail: (...a) => { if (opts.gmailFail) throw new Error('quota'); sent.push(a); }, search: () => [], getUserLabelByName: () => null, createLabel: () => ({}) },
    CacheService: { getScriptCache: () => ({ get: k => cache.has(k) ? cache.get(k) : null, put: (k, v) => cache.set(k, v) }) },
    PropertiesService: { getScriptProperties: () => ({ getProperty: k => props[k] || null }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    Utilities: { base64EncodeWebSafe: s => Buffer.from(s).toString('base64'), sleep() {}, getUuid: () => 'uuid' },
    UrlFetchApp: { fetch: () => ({ getContentText: () => JSON.stringify({ success: !!opts.turnstileOk }) }) },
    SpreadsheetApp: { openById: () => ({ getSheets: () => [{ getLastRow: () => 0, appendRow() {} }] }) },
    ContentService: { createTextOutput: t => ({ t, setMimeType() { return this; }, getContent() { return this.t; } }), MimeType: { JSON: 'json' } },
    Logger: { log() {} },
  };
  vm.createContext(ctx); vm.runInContext(src, ctx);
  const post = (obj, raw) => JSON.parse(ctx.doPost({ postData: { contents: raw !== undefined ? raw : JSON.stringify(obj) } }).getContent());
  return { post, sent };
}
const base = (o = {}) => Object.assign({ inquiry_type: 'experience', first_name: 'Avery', last_name: 'Lane', email: 'avery@example.com', phone: '',
  interests: ['Sunset experiences'], guest_count: '12', details: 'Hello', submission_id: 'id-' + Math.random().toString(36).slice(2), _started: Date.now() - 10000 }, o);
let pass = 0, failN = 0;
const t = (name, cond) => { console.log((cond ? 'PASS ' : 'FAIL ') + name); cond ? pass++ : failN++; };

let E = makeEnv();
let r = E.post(base());
t('valid experience inquiry -> ok:true and one email', r.ok === true && E.sent.length === 1);
const [to, subj, body, opt] = E.sent[0];
t('delivered to hello@ with Reply-To visitor', to === 'hello@littleraccoonkey.com' && opt.replyTo === 'avery@example.com');
t('subject prefix for agent filter', subj.startsWith('[LRK Inquiry] Plan Your Experience | Avery Lane'));
const json = JSON.parse(body.split('--- LRK-INQUIRY-JSON ---')[1].split('--- END ---')[0]);
t('JSON block parses and keeps V2 keys', ['inquiry_type','inquiry_label','first_name','last_name','email','phone','organization','partner_category','interests','preferred_date','date_flexibility','guest_count','budget','details','heard_about','source_page','received_at'].every(k => k in json));
t('JSON block has new attribution keys', ['referral_id','utm_source','utm_campaign','landing_page','inquiry_source','submission_id','job_title','partner_frequency','itinerary'].every(k => k in json));
t('phone optional', json.phone === '');

E = makeEnv(); const dup = base(); E.post(dup); r = E.post(dup);
t('duplicate submission_id is delivered once', r.ok === true && E.sent.length === 1);

E = makeEnv(); r = E.post(base({ _hp: 'http://spam' }));
t('honeypot -> silent ok, nothing sent', r.ok === true && E.sent.length === 0);
E = makeEnv(); r = E.post(base({ _started: Date.now() }));
t('too-fast submission -> nothing sent', E.sent.length === 0);
E = makeEnv(); r = E.post(base({ details: 'http://a http://b http://c' }));
t('link spam -> nothing sent', E.sent.length === 0);

E = makeEnv(); r = E.post(base({ email: 'not-an-email' }));
t('invalid email -> ok:false with message', r.ok === false && /email/.test(r.error));
E = makeEnv(); r = E.post(base({ inquiry_type: 'booking' }));
t('unknown inquiry type rejected', r.ok === false);
E = makeEnv(); r = E.post(base({ guest_count: '' }));
t('experience without guest count rejected', r.ok === false);
E = makeEnv(); r = E.post(base({ inquiry_type: 'partnership', guest_count: '', organization: 'Harbor Hotel', job_title: '' }));
t('partnership requires title', r.ok === false && /title/.test(r.error));
E = makeEnv(); r = E.post(base({ inquiry_type: 'partnership', guest_count: '', organization: 'Harbor Hotel', job_title: 'Chief Concierge', partner_frequency: 'Monthly' }));
t('partnership without guest count accepted', r.ok === true && E.sent.length === 1 && E.sent[0][1].includes('Explore a Partnership'));
t('partnership email omits date/guests/budget lines', !/Guest count:/.test(E.sent[0][2]) && /Title:\s+Chief Concierge/.test(E.sent[0][2]));
E = makeEnv(); r = E.post(null, '{not json');
t('malformed body -> ok:false', r.ok === false);
E = makeEnv(); r = E.post(base({ first_name: 'Evil\r\nBcc: x@y.com', organization: 'A\nB' }));
t('newlines stripped from header-bound fields', r.ok === true && !/[\r\n]/.test(E.sent[0][1]));
E = makeEnv(); r = E.post(base({ guest_count: '12; DROP', preferred_date: '<script>' }));
t('non-numeric guest count rejected', r.ok === false);

E = makeEnv(); let last;
for (let i = 0; i < 4; i++) last = E.post(base());
t('per-email limit: 4th within the hour refused, 3 delivered', last.ok === false && E.sent.length === 3);
E = makeEnv(); for (let i = 0; i < 21; i++) last = E.post(base({ email: `p${i}@example.com` }));
t('global limit: 21st in a minute refused', last.ok === false && E.sent.length === 20);

E = makeEnv({ gmailFail: true }); r = E.post(base());
t('Gmail failure -> ok:false (visitor sees error, not success)', r.ok === false);
E = makeEnv({ props: { TURNSTILE_SECRET: 'x' }, turnstileOk: false }); r = E.post(base());
t('Turnstile enabled and failed -> refused', r.ok === false && E.sent.length === 0);
E = makeEnv({ props: { TURNSTILE_SECRET: 'x' }, turnstileOk: true }); r = E.post(base());
t('Turnstile enabled and passed -> delivered', r.ok === true && E.sent.length === 1);
E = makeEnv({ props: { TO_EMAIL: 'ops@littleraccoonkey.com' } }); E.post(base());
t('TO_EMAIL property overrides recipient', E.sent[0][0] === 'ops@littleraccoonkey.com');
console.log(`\n${pass} passed, ${failN} failed`); process.exit(failN ? 1 : 0);
