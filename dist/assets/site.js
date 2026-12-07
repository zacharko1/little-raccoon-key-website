/* Little Raccoon Key — site behaviour. Owner settings live in assets/config.js (window.LRK_CONFIG). */
{
const CFG = Object.assign({
  inquiryEndpoint: '',        // Google Apps Script web-app URL (docs/BACKEND_SETUP.md). Blank = inquiries open the visitor's email app, pre-addressed to hello@.
  inquiryEmail: 'hello@littleraccoonkey.com',
  gaMeasurementId: '',        // GA4 measurement ID, e.g. G-XXXXXXX. Blank = no analytics script, no cookies.
  turnstileSiteKey: '',       // optional Cloudflare Turnstile site key (public). Blank = honeypot + timing + server rate limits only.
}, window.LRK_CONFIG || {});
const store = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null'); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } };
const sstore = (k, v) => { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } };

/* Analytics: GA4 loads only when an ID is set. Every event is also kept in window.LRK_EVENTS for QA. */
window.LRK_EVENTS = [];
const track = (name, params = {}) => { window.LRK_EVENTS.push([name, params]); try { window.gtag && window.gtag('event', name, params); } catch (e) {} };
if (CFG.gaMeasurementId) {
  const s = document.createElement('script');
  s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(CFG.gaMeasurementId);
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function(){ dataLayer.push(arguments); };
  gtag('js', new Date()); gtag('config', CFG.gaMeasurementId);
}

/* Attribution: partner referral codes (?ref=), UTM tags, first landing page and referrer.
   First touch is kept for the visitor; a later tagged visit updates the "last" values. */
(() => {
  const q = new URLSearchParams(location.search);
  const pick = {};
  ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(k => { if (q.get(k)) pick[k] = q.get(k).slice(0, 100); });
  const ref = q.get('ref') || q.get('partner');
  if (ref) pick.referral_id = ref.replace(/[^\w.-]/g, '').slice(0, 60);
  const now = new Date().toISOString();
  const attr = store('lrk_attr') || {};
  if (!attr.first) attr.first = Object.assign({ landing_page: location.pathname + location.search, first_referrer: document.referrer || '', at: now }, pick);
  if (Object.keys(pick).length) attr.last = Object.assign({ landing_page: location.pathname + location.search, at: now }, pick);
  store('lrk_attr', attr);
})();

document.addEventListener('click', e => {
  const a = e.target.closest('[data-cta]');
  if (!a) return;
  track('cta_click', { cta: a.dataset.cta, page: document.body.dataset.page || '' });
  sstore('lrk_cta', a.dataset.cta + '@' + (document.body.dataset.page || ''));
  if (a.dataset.brochure) track('brochure_download', { brochure: a.dataset.brochure });
});

/* Header: solid once the home hero is passed */
const hdr = document.querySelector('.hdr');
if (hdr && document.body.classList.contains('home')) {
  const onScroll = () => hdr.classList.toggle('solid', window.scrollY > window.innerHeight * 0.55);
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });
}

/* Mobile menu */
const drawer = document.getElementById('drawer');
const openBtn = document.querySelector('.menu-btn');
if (drawer && openBtn) {
  const closeBtn = drawer.querySelector('.drawer-close');
  const setOpen = (open) => {
    drawer.classList.toggle('open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    openBtn.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
    setTimeout(() => (open ? closeBtn : openBtn).focus(), open ? 60 : 0);
  };
  openBtn.addEventListener('click', () => setOpen(true));
  closeBtn.addEventListener('click', () => setOpen(false));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && drawer.classList.contains('open')) setOpen(false); });
  drawer.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setOpen(false)));
}

/* Experiences index: highlight current section */
const idx = document.querySelectorAll('.index a');
if (idx.length && 'IntersectionObserver' in window) {
  const map = new Map([...idx].map(a => [a.getAttribute('href').slice(1), a]));
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if (en.isIntersecting) {
        idx.forEach(a => a.classList.remove('on'));
        const a = map.get(en.target.id);
        if (a) { a.classList.add('on'); a.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
      }
    });
  }, { rootMargin: '-45% 0px -50% 0px' });
  map.forEach((a, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
}

/* Gallery: filters + lightbox */
const masonry = document.querySelector('.masonry');
if (masonry) {
  const tiles = [...masonry.querySelectorAll('button')];
  document.querySelectorAll('.filters .chip').forEach(chip => chip.addEventListener('click', () => {
    document.querySelectorAll('.filters .chip').forEach(c => c.setAttribute('aria-pressed', String(c === chip)));
    const f = chip.dataset.f;
    tiles.forEach(t => t.hidden = f !== 'all' && !t.dataset.cat.split(' ').includes(f));
  }));
  const lb = document.querySelector('.lb'), cap = lb.querySelector('.lb-cap');
  const img = document.createElement('img'); img.alt = ''; lb.querySelector('.lb-stage').appendChild(img);
  let i = 0, last = null;
  const vis = () => tiles.filter(t => !t.hidden);
  const show = (k) => {
    const v = vis(); i = (k + v.length) % v.length;
    const t = v[i]; img.src = t.dataset.full; img.alt = t.querySelector('img').alt;
    cap.textContent = t.querySelector('img').alt + '  (' + (i + 1) + ' of ' + v.length + ')';
  };
  const open = (t) => { last = t; lb.classList.add('open'); document.body.style.overflow = 'hidden'; show(vis().indexOf(t)); lb.querySelector('.lb-close').focus(); };
  const close = () => { lb.classList.remove('open'); document.body.style.overflow = ''; last && last.focus(); };
  tiles.forEach(t => t.addEventListener('click', () => open(t)));
  lb.querySelector('.lb-close').addEventListener('click', close);
  lb.querySelector('.lb-prev').addEventListener('click', () => show(i - 1));
  lb.querySelector('.lb-next').addEventListener('click', () => show(i + 1));
  lb.addEventListener('click', e => { if (e.target.classList.contains('lb-stage')) close(); });
  document.addEventListener('keydown', e => {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(i - 1);
    if (e.key === 'ArrowRight') show(i + 1);
  });
}

/* Inquiry form */
const form = document.getElementById('inquiry');
if (form) {
  const $ = (n) => form.querySelector(`[name="${n}"]`);
  // No endpoint configured yet: inquiries are handed to the visitor's email app, addressed to hello@, fully pre-written.
  const EMAIL_MODE = !CFG.inquiryEndpoint;
  const submitBtn = form.querySelector('[type=submit]');
  const btnLabel = 'Send inquiry';
  submitBtn.textContent = btnLabel;
  $('_started').value = String(Date.now());
  if (CFG.turnstileSiteKey && !EMAIL_MODE) {   // optional bot check, loaded only when configured
    const w = document.createElement('div'); w.className = 'cf-turnstile'; w.dataset.sitekey = CFG.turnstileSiteKey; w.style.margin = '0 0 18px';
    form.querySelector('.submit').before(w);
    const t = document.createElement('script'); t.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js'; t.async = true; t.defer = true; document.head.appendChild(t);
  }
  const ITINS = JSON.parse(form.dataset.itins || '{}');
  const newId = () => (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2);
  let submissionId = newId(), sending = false, sent = false;

  /* Prefill from the link that brought the visitor here:
     #experience #event #partnership | #xp-<experience> | #ev-<event> | #it-<sample day> */
  const flow = form.querySelector('.flow');
  const pick = (v) => { const r = form.querySelector(`[name=inquiry_type][value=${v}]`); if (r) r.checked = true; };
  const itinNote = form.querySelector('.itin-note');
  const applyHash = () => {
    const h = decodeURIComponent(location.hash.slice(1));
    if (!h) return;
    if (h === 'partnership') pick('partnership');
    else if (h === 'event' || h.startsWith('ev-')) pick('event');
    else if (h === 'experience' || h.startsWith('xp-') || h.startsWith('it-')) pick('experience');
    if (h.startsWith('it-') && ITINS[h.slice(3)]) {
      const it = h.slice(3);
      form.querySelectorAll('input[name=interests][data-its]').forEach(b => { if (b.dataset.its.split(' ').includes(it)) b.checked = true; });
      $('itinerary').value = ITINS[it];
      itinNote.querySelector('[data-itin-name]').textContent = ITINS[it];
      itinNote.hidden = false;
    }
    const box = form.querySelector(`input[name=interests][data-slug="${h.replace(/^(xp|ev)-/, '')}"]`);
    if (box) box.checked = true;
  };
  /* Show only the questions that belong to the chosen inquiry type */
  const syncType = () => {
    const t = (form.querySelector('[name=inquiry_type]:checked') || {}).value;
    flow.hidden = !t;
    if (!t) return;
    form.querySelectorAll('[data-for]').forEach(el => { el.hidden = !el.dataset.for.split(' ').includes(t); });
    form.querySelectorAll('[data-label-for]').forEach(el => { el.hidden = el.dataset.labelFor !== t; });
    form.querySelectorAll('[data-req-for]').forEach(el => { el.required = el.dataset.reqFor.split(' ').includes(t); });
    const ta = form.querySelector('#f-details'); ta.placeholder = ta.dataset['ph' + t[0].toUpperCase() + t.slice(1)] || '';
    if (t !== 'experience') { itinNote.hidden = true; $('itinerary').value = ''; }
    form.querySelectorAll('.field.bad').forEach(f => f.classList.remove('bad'));
  };
  form.querySelectorAll('[name=inquiry_type]').forEach(r => r.addEventListener('change', () => { syncType(); track('inquiry_type_selected', { inquiry_type: r.value }); }));
  applyHash(); syncType();
  window.addEventListener('hashchange', () => { applyHash(); syncType(); });

  /* Date input cannot be in the past */
  const d = new Date(); const iso = (x) => `${x.getFullYear()}-${String(x.getMonth()+1).padStart(2,'0')}-${String(x.getDate()).padStart(2,'0')}`;
  $('preferred_date').min = iso(d);

  const alertBox = form.querySelector('.form-alert');
  const fail = (el, on) => el.closest('.field') && el.closest('.field').classList.toggle('bad', on);
  const validate = () => {
    let first = null;
    form.querySelectorAll('input[required],select[required],textarea[required]').forEach(el => {
      if (el.closest('[hidden]')) return;
      const ok = el.checkValidity() && String(el.value).trim() !== '';
      fail(el, !ok); if (!ok && !first) first = el;
    });
    const phone = $('phone');
    const pOk = !phone.value.trim() || phone.value.replace(/\D/g, '').length >= 7;
    fail(phone, !pOk); if (!pOk && !first) first = phone;
    return first;
  };
  form.addEventListener('input', e => { if (e.target.closest('.field.bad')) fail(e.target, false); });

  const vis = (n) => { const el = $(n); return el && !el.closest('[hidden]'); };
  const val = (f, n) => vis(n) ? String(f.get(n) || '').trim() : '';
  const collect = () => {
    const f = new FormData(form);
    const type = f.get('inquiry_type');
    const labels = { experience: 'Plan Your Experience', event: 'Inquire About an Event', partnership: 'Explore a Partnership' };
    const attr = store('lrk_attr') || {}; const first = attr.first || {}; const last = attr.last || {};
    const a = (k) => last[k] || first[k] || '';
    return {
      inquiry_type: type,
      inquiry_label: labels[type] || type,
      first_name: val(f, 'first_name'), last_name: val(f, 'last_name'),
      email: val(f, 'email'), phone: val(f, 'phone'),
      organization: val(f, 'organization'), job_title: val(f, 'job_title'),
      partner_category: val(f, 'partner_category'), partner_frequency: val(f, 'partner_frequency'),
      interests: [...form.querySelectorAll('input[name=interests]:checked')].filter(i => !i.closest('[hidden]')).map(i => i.value),
      itinerary: type === 'experience' ? String(f.get('itinerary') || '') : '',
      preferred_date: val(f, 'preferred_date'), date_flexibility: val(f, 'date_flexibility'),
      guest_count: val(f, 'guest_count'), budget: val(f, 'budget'),
      details: val(f, 'details'), heard_about: val(f, 'heard_about'),
      referral_id: a('referral_id'),
      utm_source: a('utm_source'), utm_medium: a('utm_medium'), utm_campaign: a('utm_campaign'), utm_term: a('utm_term'), utm_content: a('utm_content'),
      landing_page: first.landing_page || '', first_referrer: first.first_referrer || '',
      inquiry_source: sstore('lrk_cta') || (location.hash ? 'link' + location.hash : 'direct'),
      source_page: document.referrer || '',
      submission_id: submissionId,
      submitted_at: new Date().toString(),
      _hp: f.get('company_website') || '',
      _started: Number(f.get('_started')),
      _ts_token: (form.querySelector('[name="cf-turnstile-response"]') || {}).value || '',
    };
  };

  const emailPreview = (p, compact) => [
    `To: ${CFG.inquiryEmail}`,
    `Reply-To: ${p.first_name} ${p.last_name} <${p.email}>`,
    `Subject: [LRK Inquiry] ${p.inquiry_label} | ${p.first_name} ${p.last_name}${p.organization ? ' | ' + p.organization : ''}${p.preferred_date ? ' | ' + p.preferred_date : ''}`,
    '',
    `Inquiry type:      ${p.inquiry_label}`,
    `Name:              ${p.first_name} ${p.last_name}`,
    `Email:             ${p.email}`,
    `Phone:             ${p.phone || '—'}`,
    `Organization:      ${p.organization || '—'}${p.partner_category ? ' (' + p.partner_category + ')' : ''}`,
    p.inquiry_type === 'partnership' ? `Title:             ${p.job_title || '—'}` : null,
    p.inquiry_type === 'partnership' ? `Frequency:         ${p.partner_frequency || '—'}` : null,
    `Interests:         ${p.interests.join('; ') || '—'}`,
    p.itinerary ? `Sample day:        ${p.itinerary}` : null,
    p.inquiry_type === 'partnership' ? null : `Preferred date:    ${p.preferred_date || 'Not set'} (${p.date_flexibility || 'flexibility not stated'})`,
    p.inquiry_type === 'partnership' ? null : `Guest count:       ${p.guest_count || '—'}`,
    p.inquiry_type === 'partnership' ? null : `Budget:            ${p.budget || 'Not shared'}`,
    `Heard about us:    ${p.heard_about || '—'}`,
    `Referral:          ${p.referral_id || '—'}`,
    `Campaign:          ${[p.utm_source, p.utm_medium, p.utm_campaign].filter(Boolean).join(' / ') || '—'}`,
    `Source:            ${p.inquiry_source}`,
    '',
    'Details:', p.details || '—',
    '',
    '--- LRK-INQUIRY-JSON ---',
    JSON.stringify(Object.fromEntries(Object.entries(p).filter(([k]) => !k.startsWith('_') && (!compact || (p[k] !== '' && !(Array.isArray(p[k]) && !p[k].length))))), null, compact ? 0 : 2),
    '--- END ---',
  ].filter(x => x !== null).join('\n');

  const showError = (msg) => {
    alertBox.textContent = '';
    alertBox.append(msg + ' You can also write to us directly at ');
    const a = document.createElement('a'); a.href = 'mailto:' + CFG.inquiryEmail; a.textContent = CFG.inquiryEmail; alertBox.append(a, '.');
    alertBox.classList.add('show'); alertBox.focus && alertBox.scrollIntoView({ block: 'center', behavior: 'smooth' });
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (sending || sent) return;               // no duplicate submissions
    alertBox.classList.remove('show');
    if (!form.querySelector('[name=inquiry_type]:checked')) {
      alertBox.textContent = 'Please choose what you would like to plan.'; alertBox.classList.add('show');
      form.querySelector('[name=inquiry_type]').focus(); return;
    }
    const bad = validate();
    if (bad) {
      alertBox.textContent = 'A few details are missing. The fields marked below need your attention.';
      alertBox.classList.add('show'); bad.focus(); return;
    }
    const p = collect();
    if (p._hp || Date.now() - p._started < 2500) { sent = true; return finish(p, false); }  // likely automated: show thanks, send nothing
    sending = true; submitBtn.disabled = true; submitBtn.textContent = EMAIL_MODE ? 'Opening your email…' : 'Sending your inquiry…';
    if (EMAIL_MODE) {
      const text = emailPreview(p, true);
      const subject = text.split('\n').find(l => l.startsWith('Subject: ')).slice(9);
      let body = text.split('\n').slice(4).join('\n');
      const mk = (b) => 'mailto:' + CFG.inquiryEmail + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(b);
      // keep the link within what every email app accepts (~2,000 characters): drop the data block first, then shorten notes
      if (mk(body).length > 1900) body = body.split('\n--- LRK-INQUIRY-JSON ---')[0];
      while (mk(body).length > 1900 && body.length > 400) body = body.slice(0, -120).replace(/\s+\S*$/, '') + ' […]';
      const href = mk(body);
      sending = false; sent = true;
      track('inquiry_email_handoff', { inquiry_type: p.inquiry_type });
      window.location.href = href;
      return finish(p, true, href, body);
    }
    let out = null;
    try {
      const ctrl = new AbortController(); const timer = setTimeout(() => ctrl.abort(), 20000);
      const res = await fetch(CFG.inquiryEndpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(p), signal: ctrl.signal });
      clearTimeout(timer);
      out = await res.json();
    } catch (err) { out = null; }
    sending = false;
    if (out && out.ok === true) {                // only an explicit success from the server counts
      sent = true;
      track('generate_lead', { inquiry_type: p.inquiry_type, referral_id: p.referral_id || undefined });
      track('inquiry_' + p.inquiry_type, { interests: p.interests.join('|').slice(0, 100) });
      return finish(p, false);
    }
    submitBtn.disabled = false; submitBtn.textContent = btnLabel;
    track('inquiry_failed', { inquiry_type: p.inquiry_type, reason: (out && out.error) || 'network' });
    showError(out && out.error ? out.error : 'Your inquiry could not be sent just now. Please try again in a moment.');
  });

  function finish(p, handoff, href, body) {
    const done = document.querySelector('.done');
    done.querySelector('[data-first]').textContent = p.first_name || 'there';
    done.querySelectorAll('[data-email]').forEach(el => el.textContent = p.email);
    done.querySelectorAll('[data-done]').forEach(el => el.classList.toggle('on', el.dataset.done === p.inquiry_type));
    const ho = done.querySelector('.handoff');
    done.querySelector('.kicker').textContent = handoff ? 'Almost there' : 'Inquiry received';
    ho.hidden = !handoff;
    done.querySelectorAll('[data-done]').forEach(el => { if (handoff) el.classList.remove('on'); });
    if (handoff) {
      ho.querySelector('pre').textContent = 'To: ' + CFG.inquiryEmail + '\n' + body;
      ho.querySelector('.mail-again').href = href;
      ho.querySelector('.copy-inq').addEventListener('click', async (ev) => {
        try { await navigator.clipboard.writeText('To: ' + CFG.inquiryEmail + '\n' + body); ev.target.textContent = 'Copied'; } catch (e) { ev.target.textContent = 'Select the text below to copy'; }
      });
    }
    form.hidden = true; done.classList.add('show');
    done.scrollIntoView({ behavior: 'smooth', block: 'start' });
    done.querySelector('h2').focus();
  }
}
}
