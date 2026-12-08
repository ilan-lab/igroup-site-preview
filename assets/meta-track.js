/* meta-track.js - small shared Meta Pixel helper (I-Group sites).
 * Requires the standard Meta base code (fbq) in <head>. Safe no-op if fbq is missing.
 * - window.igMetaTrack(name, params, isCustom): fires an event with a fresh UUID eventID
 *   (the same id can be reused later for Conversions API deduplication).
 * - Contact event on every wa.me / api.whatsapp.com click and every tel: click,
 *   with contact_method (whatsapp|phone) and contact_number.
 * - Thank-you pages (static sites): Lead / CompleteRegistration once per browser session.
 * Wrapped in try/catch: tracking must never break the page or the navigation. */
(function () {
  'use strict';
  if (window.igMetaTrack) return;

  function uuid() {
    try { if (window.crypto && crypto.randomUUID) return crypto.randomUUID(); } catch (e) {}
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
      var r = Math.random() * 16 | 0;
      return (c === 'x' ? r : (r & 3 | 8)).toString(16);
    });
  }

  function fire(name, params, isCustom) {
    var id = uuid();
    try {
      if (typeof window.fbq === 'function') {
        window.fbq(isCustom ? 'trackCustom' : 'track', name, params || {}, { eventID: id });
      }
    } catch (e) {}
    return id;
  }
  window.igMetaTrack = fire;

  function digits(s) { return (s || '').replace(/[^\d]/g, ''); }
  function intl(d) {
    if (!d) return '';
    if (d.indexOf('972') === 0) return '+' + d;
    if (d.charAt(0) === '0') return '+972' + d.slice(1);
    return '+' + d;
  }

  document.addEventListener('click', function (ev) {
    try {
      var el = ev.target;
      var a = el && el.closest ? el.closest('a[href]') : null;
      if (!a) return;
      var proto = a.protocol, host = (a.hostname || '').toLowerCase();
      var params = { page_path: location.pathname };
      if (proto === 'tel:') {
        params.contact_method = 'phone';
        params.contact_number = intl(digits(decodeURIComponent(a.getAttribute('href').replace(/^tel:/i, ''))));
        fire('Contact', params);
      } else if (host === 'wa.me' || host === 'api.whatsapp.com' || host === 'wa.link') {
        var num = digits(host === 'api.whatsapp.com' ? new URLSearchParams(a.search).get('phone') : a.pathname);
        if (num) {
          params.contact_method = 'whatsapp';
          params.contact_number = intl(num);
          fire('Contact', params);
        } else {
          /* wa.me/?text=... is a share link without a number: not a contact with us */
          fire('ShareWhatsApp', { page_path: location.pathname }, true);
        }
      }
    } catch (e) {}
  }, true);

  /* Thank-you pages (FormSubmit redirects here after a successful submit). Once per session per page, so a refresh does not double count. */
  var TY = {
    '/thank-you/contact': ['Lead', { content_name: 'contact_form' }],
    '/thank-you/consultation': ['Lead', { content_name: 'phone_consultation_form' }],
    '/thank-you/newsletter': ['CompleteRegistration', { content_name: 'newsletter' }]
  };
  try {
    var p = location.pathname.replace(/\.html$/, '').replace(/\/$/, '');
    var cfg = TY[p];
    if (cfg) {
      var key = 'ig_meta_ty_' + p, seen = false;
      try { seen = sessionStorage.getItem(key); } catch (e) {}
      if (!seen) {
        try { sessionStorage.setItem(key, '1'); } catch (e) {}
        fire(cfg[0], cfg[1]);
      }
    }
  } catch (e) {}
})();
