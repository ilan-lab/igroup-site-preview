/* meta-track.js - shared Meta Pixel helper + cookie-consent banner (I-Group sites).
 * Loaded from the page's <head>:
 *   <script src="/meta-track.js" data-pixel="PIXEL_ID" data-theme="igroup|euro|amiram"
 *           data-lang="he|ru" data-privacy="/privacy"></script>
 *
 * CONSENT: the Meta base code (and connect.facebook.net) is NOT loaded until the visitor clicks "accept".
 *   - choice stored in localStorage key 'ig_cookie_consent' = 'granted' | 'denied'
 *   - no choice yet -> banner is shown, nothing is loaded or sent
 *   - granted -> Meta base code is injected, fbq('consent','grant') before init, PageView is sent
 *   - denied  -> no pixel, ever (until the visitor changes the choice)
 * Click events (Contact / ...) that happen before consent are NOT sent and NOT replayed later.
 * Thank-you-page conversions (Lead / CompleteRegistration) fire when the visitor accepts while on that page.
 * Every event gets a UUID eventID (reusable later for Conversions API deduplication).
 * Wrapped in try/catch: tracking must never break the page or the navigation. */
(function () {
  'use strict';
  if (window.igMetaTrack) return;

  var script = document.currentScript;
  var PIXEL = script ? (script.getAttribute('data-pixel') || '') : '';
  var THEME = script ? (script.getAttribute('data-theme') || 'igroup') : 'igroup';
  var LANG = (script && script.getAttribute('data-lang')) || ((document.documentElement.lang || 'he').slice(0, 2).toLowerCase() === 'ru' ? 'ru' : 'he');
  var PRIVACY = script ? (script.getAttribute('data-privacy') || '') : '';
  var KEY = 'ig_cookie_consent';

  function uuid() {
    try { if (window.crypto && crypto.randomUUID) return crypto.randomUUID(); } catch (e) {}
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
      var r = Math.random() * 16 | 0;
      return (c === 'x' ? r : (r & 3 | 8)).toString(16);
    });
  }

  /* ---------- consent state ---------- */
  var consent = null; /* null = not chosen, 'granted', 'denied' */
  try { var v = localStorage.getItem(KEY); if (v === 'granted' || v === 'denied') consent = v; } catch (e) {}
  var pixelLoaded = false;

  /* ---------- Meta base code, injected only after consent ---------- */
  function loadPixel() {
    if (pixelLoaded || !PIXEL) return;
    pixelLoaded = true;
    try {
      !function (f, b, e, v, n, t, s) {
        if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
        if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0;
        t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
      }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
      window.fbq('consent', 'grant');
      window.fbq('init', PIXEL);
      send('PageView', {}, false);
    } catch (e) {}
  }

  function send(name, params, isCustom, id) {
    id = id || uuid();
    try {
      if (typeof window.fbq === 'function') {
        window.fbq(isCustom ? 'trackCustom' : 'track', name, params || {}, { eventID: id });
      }
    } catch (e) {}
    return id;
  }

  function fire(name, params, isCustom) {
    var id = uuid();
    if (consent === 'granted') return send(name, params, isCustom, id);
    return id; /* no consent (not chosen yet, or rejected): nothing is queued or sent */
  }
  window.igMetaTrack = fire;
  window.igConsent = {
    get: function () { return consent; },
    open: function () { showBanner(); }
  };

  function setConsent(value) {
    consent = value;
    try { localStorage.setItem(KEY, value); } catch (e) {}
    if (value === 'granted') {
      loadPixel();
      thankYouEvent();
    }
    hideBanner();
  }

  /* ---------- click tracking (wa.me / tel:) ---------- */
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

  /* ---------- Thank-you pages (FormSubmit redirects here after a successful submit) ---------- */
  var TY = {
    '/thank-you/contact': ['Lead', { content_name: 'contact_form' }],
    '/thank-you/consultation': ['Lead', { content_name: 'phone_consultation_form' }],
    '/thank-you/newsletter': ['CompleteRegistration', { content_name: 'newsletter' }]
  };
  function thankYouEvent() {
    try {
      if (consent !== 'granted') return; /* retried when the visitor accepts */
      var p = location.pathname.replace(/\.html$/, '').replace(/\/$/, '');
      var cfg = TY[p];
      if (!cfg) return;
      var key = 'ig_meta_ty_' + p, seen = false;
      try { seen = sessionStorage.getItem(key); } catch (e) {}
      if (!seen) {
        try { sessionStorage.setItem(key, '1'); } catch (e) {}
        send(cfg[0], cfg[1], false);
      }
    } catch (e) {}
  }

  /* ---------- banner ---------- */
  var T = {
    he: {
      dir: 'rtl', label: 'הודעה על שימוש בעוגיות',
      text: 'אנחנו משתמשים בעוגיות כדי לשפר את חוויית הגלישה ולמדוד את יעילות הפרסום שלנו.',
      accept: 'אישור', reject: 'דחייה', privacy: 'מדיניות פרטיות'
    },
    ru: {
      dir: 'ltr', label: 'Уведомление об использовании файлов cookie',
      text: 'Мы используем файлы cookie, чтобы улучшить ваш опыт просмотра и измерять эффективность нашей рекламы.',
      accept: 'Принять', reject: 'Отклонить', privacy: 'Политика конфиденциальности'
    }
  };
  var THEMES = {
    /* accept button: background / text. Blue = I-Group primary; orange = brand orange of Euro Clinic / Amiram. */
    igroup: { bg: '#0a5adb', fg: '#ffffff', hover: '#0847ad', accent: '#0a5adb' },
    euro:   { bg: '#F07C1E', fg: '#2B211B', hover: '#E8661A', accent: '#F07C1E' },
    amiram: { bg: '#F07C1E', fg: '#1d2433', hover: '#E8661A', accent: '#F07C1E' }
  };
  var banner = null;

  function css() {
    var t = THEMES[THEME] || THEMES.igroup;
    return '#ig-consent{position:fixed;z-index:2147482000;bottom:16px;right:16px;left:auto;width:min(420px,calc(100vw - 32px));' +
      'background:#fff;color:#1f2937;border:1px solid #e5e7eb;border-top:4px solid ' + t.accent + ';border-radius:14px;' +
      'box-shadow:0 10px 30px rgba(0,0,0,.18);padding:16px 18px 14px;font:15px/1.5 Heebo,Assistant,Arial,sans-serif;box-sizing:border-box}' +
      '#ig-consent *{box-sizing:border-box}' +
      '#ig-consent p{margin:0 0 12px;font-size:15px;line-height:1.5;color:#1f2937}' +
      '#ig-consent .ig-c-actions{display:flex;gap:10px;flex-wrap:wrap;align-items:center}' +
      '#ig-consent button{font:inherit;font-weight:700;font-size:15px;min-height:44px;padding:8px 22px;border-radius:10px;cursor:pointer;border:2px solid transparent}' +
      '#ig-consent .ig-c-accept{background:' + t.bg + ';color:' + t.fg + '}' +
      '#ig-consent .ig-c-accept:hover{background:' + t.hover + '}' +
      '#ig-consent .ig-c-reject{background:#fff;color:#1f2937;border-color:#6b7280}' +
      '#ig-consent .ig-c-reject:hover{background:#f3f4f6}' +
      '#ig-consent button:focus-visible,#ig-consent a:focus-visible{outline:3px solid #1d4ed8;outline-offset:2px}' +
      '#ig-consent a.ig-c-privacy{color:#1f2937;text-decoration:underline;font-size:14px;margin-inline-start:auto;padding:6px 2px}' +
      /* Mobile: full-width card that sits above fixed WhatsApp / CTA bars (offset is measured in JS) */
      '@media (max-width:640px){#ig-consent{left:12px;right:12px;width:auto;padding:14px 14px 12px}' +
      '#ig-consent .ig-c-actions button{flex:1 1 0}}';
  }

  function fixedBottomObstacles() {
    /* returns the highest top edge (distance from viewport bottom) of fixed elements touching the bottom (WA button, sticky CTA) */
    var maxUp = 0, vh = window.innerHeight;
    var els = document.body ? document.body.querySelectorAll('*') : [];
    for (var i = 0; i < els.length; i++) {
      var e = els[i];
      if (e === banner || (banner && banner.contains(e))) continue;
      var s = getComputedStyle(e);
      if (s.position !== 'fixed' || s.display === 'none' || s.visibility === 'hidden') continue;
      var r = e.getBoundingClientRect();
      if (r.width < 30 || r.height < 30 || r.height > vh * 0.5) continue;
      if (r.bottom >= vh - 40 && r.top < vh) {
        var up = vh - r.top;
        if (up > maxUp) maxUp = up;
      }
    }
    return maxUp;
  }

  function placeBanner() {
    if (!banner) return;
    try {
      var up = fixedBottomObstacles();
      banner.style.bottom = (up > 0 ? Math.round(up + 12) : 16) + 'px';
    } catch (e) {}
  }

  function showBanner() {
    if (banner || !document.body) return;
    var t = T[LANG] || T.he;
    var st = document.createElement('style');
    st.id = 'ig-consent-style';
    st.textContent = css();
    document.head.appendChild(st);

    banner = document.createElement('div');
    banner.id = 'ig-consent';
    banner.setAttribute('role', 'region');
    banner.setAttribute('aria-label', t.label);
    banner.setAttribute('dir', t.dir);
    banner.setAttribute('lang', LANG);

    var p = document.createElement('p');
    p.id = 'ig-consent-text';
    p.textContent = t.text;
    banner.appendChild(p);

    var row = document.createElement('div');
    row.className = 'ig-c-actions';
    var acc = document.createElement('button');
    acc.type = 'button'; acc.className = 'ig-c-accept'; acc.textContent = t.accept;
    var rej = document.createElement('button');
    rej.type = 'button'; rej.className = 'ig-c-reject'; rej.textContent = t.reject;
    acc.addEventListener('click', function () { setConsent('granted'); });
    rej.addEventListener('click', function () { setConsent('denied'); });
    row.appendChild(acc); row.appendChild(rej);
    if (PRIVACY) {
      var a = document.createElement('a');
      a.className = 'ig-c-privacy'; a.href = PRIVACY; a.textContent = t.privacy;
      row.appendChild(a);
    }
    banner.appendChild(row);
    document.body.appendChild(banner);
    placeBanner();
    window.addEventListener('resize', placeBanner);
    window.addEventListener('orientationchange', placeBanner);
    setTimeout(placeBanner, 800);
  }

  function hideBanner() {
    if (!banner) return;
    try { banner.parentNode.removeChild(banner); } catch (e) {}
    banner = null;
  }

  function start() {
    if (consent === 'granted') { loadPixel(); thankYouEvent(); return; }
    if (consent === 'denied') return;
    showBanner();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
