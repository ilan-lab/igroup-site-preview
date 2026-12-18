"""Idempotent post-process: turn dead React <button>s into real <a> links, fix tel button,
add floating WhatsApp button. Usage: python3 fix_nav.py [root_dir]"""
import html as htmlmod
import os
import re
import sys
from urllib.parse import quote

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
NAV = {'דף הבית': '/', 'טכנולוגיות': '/#products', 'קריותרפיה': '/cryotherapy', 'קינסיותרפיה': '/kin',
       'וטרינריה': '/vet', 'שירותים': '/#services', 'צור קשר': '/#contact', 'צור קשר להדגמה': '/#contact',
       'גלה את הטכנולוגיות שלנו': '/#products', 'חומר מחקרי': '/#clinical-research', 'חזרה לעמוד הבית': '/'}
HOME_ANCHOR = {'/#products': '#products', '/#services': '#services', '/#contact': '#contact', '/#clinical-research': '#clinical-research'}

# Talia's devices-bot WhatsApp line. Prefill names the page so inbound leads are identifiable.
WA_NUMBER = '972552478377'
WA_STYLE = (
    'position:fixed;left:16px;bottom:calc(16px + env(safe-area-inset-bottom));'
    'z-index:2147483000;width:56px;height:56px;border-radius:50%;background:#25D366;'
    'display:flex;align-items:center;justify-content:center;box-shadow:0 4px 14px rgba(0,0,0,.3)'
)
WA_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="30" height="30" fill="#fff" aria-hidden="true">'
    '<path d="M16.04 3C8.86 3 3.02 8.83 3.02 16c0 2.29.6 4.53 1.74 6.5L3 29l6.68-1.75A13 13 0 0 0 16.04 29C23.2 29 29 23.17 29 16S23.2 3 16.04 3zm0 23.8c-2 0-3.96-.54-5.67-1.55l-.4-.24-3.97 1.04 1.06-3.86-.26-.4A10.77 10.77 0 0 1 5.25 16c0-5.95 4.84-10.8 10.8-10.8 5.94 0 10.77 4.85 10.77 10.8 0 5.95-4.84 10.8-10.78 10.8zm5.92-8.08c-.32-.16-1.92-.95-2.22-1.06-.3-.1-.51-.16-.73.16-.21.33-.83 1.06-1.02 1.28-.19.21-.37.24-.7.08-.32-.16-1.36-.5-2.6-1.6-.96-.86-1.6-1.91-1.8-2.23-.18-.33-.02-.5.15-.66.14-.15.32-.38.49-.57.16-.19.21-.33.32-.54.1-.22.05-.4-.03-.57-.08-.16-.72-1.74-.99-2.38-.26-.63-.53-.54-.73-.55h-.62c-.21 0-.56.08-.86.4-.3.33-1.13 1.1-1.13 2.69 0 1.58 1.16 3.11 1.32 3.33.16.21 2.28 3.48 5.52 4.88.77.33 1.37.53 1.84.68.77.25 1.48.21 2.03.13.62-.1 1.92-.79 2.19-1.55.27-.76.27-1.41.19-1.55-.08-.13-.3-.21-.62-.37z"/></svg>'
)
# No-op on pages that already have data-wa-page; otherwise uses h1 or document.title.
WA_FALLBACK_JS = (
    "<script>(function(){var a=document.getElementById('wa-float');"
    "if(!a||a.getAttribute('data-wa-page'))return;"
    "var h=document.querySelector('h1');"
    "var t=((h&&h.textContent)||document.title||'').replace(/\\s+/g,' ')"
    ".replace(/\\s*\\|\\s*איי גרופ.*$/,'').trim();"
    "if(t.length>60)t=t.slice(0,60).trim();"
    "var msg=t?('פנייה מהאתר – '+t):'פנייה מהאתר';"
    "a.href='https://wa.me/" + WA_NUMBER + "?text='+encodeURIComponent(msg);})();</script>"
)

# Short Hebrew / product labels keyed by repo-relative path (GitHub Pages file path).
PAGE_LABELS = {
    'index.html': 'דף הבית',
    'clinic-equipment.html': 'מכשירים לקליניקות',
    'product/spine-mt-core.html': 'Spine MT Core',
    'product/spine-mt.html': 'Spine-MT',
    'product/tera-master.html': 'Therapy Master',
    'product/ultrawave-lgt-2620.html': 'Ultrawave LGT-2620',
    'product/powershocker-lgt-2500s-plus.html': 'PowerShocker LGT-2500S',
    'product/lgt-2410s.html': 'LGT-2410S',
    'product/biomag-lumina.html': 'Biomag Lumina',
    'product/raphael-707.html': 'Raphael 707',
    'product/zerovity-r9-4.html': 'Zerovity R9-4',
    'product/zerovity-r9-5.html': 'Zerovity R9-5',
    'product/ttm-3.html': 'TTM-3',
    'product/ttm-5.html': 'TTM-5',
    'product/lgt-2900u.html': 'LGT-2900U',
    'product/lgt-2900eu.html': 'LGT-2900EU',
    'product/rehamoto-5100p.html': 'RehaMoto LGT-5100P',
    'product/robotic-bed.html': 'מיטה רובוטית',
    'product/ultrasound.html': 'אולטרסאונד טיפולי',
    'chiropractic-beds.html': 'מיטות כירופרקטיקה',
    'cryotherapy.html': 'קריותרפיה',
    'shockwave-devices.html': 'מכשירי גלי הלם',
    'shockwave-therapy.html': 'טיפול בגלי הלם',
    'spinal-decompression.html': 'דקומפרסיה',
    'magnetotherapy.html': 'מגנטותרפיה',
    'kin.html': 'קינסיותרפיה',
    'kin/index.html': 'קינסיותרפיה',
    'kin/product/5100d.html': 'RehaMoto LGT-5100D',
    'kin/product/5100d-config-ii.html': 'RehaMoto LGT-5100D Config II',
    'kin/product/5100p.html': 'RehaMoto LGT-5100P',
    'vet.html': 'וטרינריה',
    'address.html': 'הוראות הגעה',
    'phone-consultation.html': 'שיחת ייעוץ',
    'accessibility.html': 'הצהרת נגישות',
    'terms.html': 'תנאי שימוש',
    'privacy.html': 'מדיניות פרטיות',
    'cancellation.html': 'מדיניות ביטולים',
    'blog/index.html': 'בלוג',
    'blog/chiropractic-table-guide.html': 'מדריך מיטה כירופרקטית',
    'blog/choosing-decompression-device.html': 'מדריך לבחירת מכשיר דקומפרסיה',
    'blog/focused-vs-radial-shockwave.html': 'גלי הלם ממוקדים מול רדיאליים',
    'blog/spinal-decompression-how-it-works.html': 'איך דקומפרסיה עובדת',
    'blog/what-is-shockwave-therapy.html': 'מה זה טיפול בגלי הלם',
    'thank-you/index.html': 'דף תודה',
    'thank-you/contact.html': 'דף תודה – פנייה',
    'thank-you/consultation.html': 'דף תודה – ייעוץ',
    'thank-you/demo.html': 'דף תודה – הדגמה',
    'thank-you/newsletter.html': 'דף תודה – ניוזלטר',
}

WA_TAG_RE = re.compile(
    r'<a id="wa-float"[^>]*>.*?</a>(?:\s*<script>\s*\(function\(\)\{var a=document\.getElementById\([\'"]wa-float[\'"]\).*?</script>)?',
    re.S,
)


def wa_message(label):
    return f'פנייה מהאתר – {label}' if label else 'פנייה מהאתר'


def wa_block(label):
    msg = wa_message(label)
    href = f'https://wa.me/{WA_NUMBER}?text={quote(msg, safe="")}'
    data = f' data-wa-page="{htmlmod.escape(label, quote=True)}"' if label else ''
    return (
        f'<a id="wa-float" href="{href}"{data} target="_blank" rel="noopener" '
        f'aria-label="WhatsApp" style="{WA_STYLE}">{WA_SVG}</a>{WA_FALLBACK_JS}'
    )


def apply_wa(h, rel):
    if 'http-equiv="refresh"' in h:
        return h
    # Skip leftover files under assets/; they are not public pages.
    if rel.startswith('assets' + os.sep) or rel.startswith('assets/'):
        return h
    label = PAGE_LABELS.get(rel.replace('\\', '/'), '')
    block = wa_block(label)
    if WA_TAG_RE.search(h):
        return WA_TAG_RE.sub(lambda _m: block, h, count=1)
    if '</body>' in h:
        return h.replace('</body>', block + '</body>', 1)
    return h


def fix(h, is_home):
    def btn(m):
        attrs, inner = m.group(1), m.group(2)
        label = re.sub(r'<[^>]+>', '', inner).strip()
        if label not in NAV: return m.group(0)
        url = NAV[label]
        if is_home: url = HOME_ANCHOR.get(url, url)
        return f'<a href="{url}"{attrs}>{inner}</a>'
    # tel: <a href="tel:..." ...><button CLS>X</button></a>  ->  <a href="tel:..." CLS>X</a>
    h = re.sub(r'<a href="tel:0549007723"([^>]*)><button([^>]*)>(.*?)</button></a>',
               lambda m: f'<a href="tel:0549007723"{m.group(2)}{" data-wrap" if False else ""}>{m.group(3)}</a>'.replace(
                   'class="', 'class="' + (re.search(r'class="([^"]*)"', m.group(1)).group(1) + ' ' if re.search(r'class="([^"]*)"', m.group(1)) else ''), 1),
               h, flags=re.S)
    h = re.sub(r'<button([^>]*)>((?:(?!</?button).)*?)</button>', btn, h, flags=re.S)
    # remove the old right-side floating WhatsApp widget (keep only our left #wa-float)
    h = re.sub(r'<div class="fixed bottom-4 right-4[^"]*"[^>]*>\s*<button[^>]*bg-green-500[^>]*>.*?</button>\s*</div>', '', h, flags=re.S)
    return h


def main():
    n = 0
    for d, _, fs in os.walk(ROOT):
        if '/.git' in d or d.endswith('/.git') or '/tools' in d or d.endswith('/tools'): continue
        for f in fs:
            if not f.endswith('.html'): continue
            p = os.path.join(d, f); h = open(p, encoding='utf-8').read()
            if 'http-equiv="refresh"' in h: continue  # redirect stubs
            rel = os.path.relpath(p, ROOT)
            nh = fix(h, rel == 'index.html')
            nh = apply_wa(nh, rel)
            if nh != h: open(p, 'w', encoding='utf-8').write(nh); n += 1
    print('fix_nav: updated', n, 'files')

if __name__ == '__main__':
    main()
