/* Owner-controlled runtime settings. Change a value, save, redeploy. Nothing secret belongs in this file: it is public. */
window.LRK_CONFIG = {
  // Google Apps Script web-app URL (docs/BACKEND_SETUP.md, step 3).
  // While blank, the inquiry form shows a "Preview mode" banner and a "Preview submission (not sent)" button, and sends nothing.
  inquiryEndpoint: '',
  inquiryEmail: 'hello@littleraccoonkey.com',

  // Google Analytics 4 measurement ID, e.g. 'G-ABC123XYZ'. Blank = no analytics script and no cookies.
  gaMeasurementId: '',

  // Optional spam protection: Cloudflare Turnstile SITE key (public by design). The SECRET key goes only in Apps Script properties.
  turnstileSiteKey: '',
};
