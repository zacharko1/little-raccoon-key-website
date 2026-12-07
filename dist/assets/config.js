/* Owner-controlled runtime settings. Change a value, save, redeploy. Nothing secret belongs in this file: it is public. */
window.LRK_CONFIG = {
  // Google Apps Script web-app URL (docs/BACKEND_SETUP.md, step 4).
  // While blank, submitting the form opens the visitor's email app with the full inquiry pre-written to hello@littleraccoonkey.com.
  // Once set, inquiries are delivered directly to hello@ by the Apps Script with no email app needed.
  inquiryEndpoint: 'https://script.google.com/macros/s/AKfycbz2KWnGxqxzhypdcjvrgcFyEcpplNG464J9Lz3uqyETNem34pS_TJXZD3Kre2c81IdD3A/exec',
  inquiryEmail: 'hello@littleraccoonkey.com',

  // Google Analytics 4 measurement ID, e.g. 'G-ABC123XYZ'. Blank = no analytics script and no cookies.
  gaMeasurementId: '',

  // Optional spam protection: Cloudflare Turnstile SITE key (public by design). The SECRET key goes only in Apps Script properties.
  turnstileSiteKey: '',
};
