# -*- coding: utf-8 -*-
"""Dec 28 2026: shockwave buying-query SEO (idempotent).

Run from repo root AFTER nov26_pages.py, nov26_sitewide.py, nov28_geo.py
and embed_shockwave_video.py:
    python3 tools/seo/dec28_shockwave_seo.py

What it does
 1. Restores EMFOCUS V / PIEZONIA cards, comparison, FAQ sentence, ItemList
    and related chips on /shockwave-devices after a nov26_pages rebuild.
 2. Adds a PowerShocker comparison table, pricing-factor FAQ (no numbers)
    and a link back to /shockwave-devices.
 3. Rewrites any remaining bare VideoObject uploadDate values to ISO-8601
    with the Israel offset.
 4. Updates sitemap lastmod for the edited shockwave URLs.
"""
import json, os, re, sys
from pathlib import Path

ROOT = Path('.')
TODAY = '2026-12-28'
UPLOAD_DATE = '2026-11-27T00:00:00+02:00'
C = 'style="color: rgb(11, 94, 215);"'
MARK_PS = 'ps-buy'
HUB_LINK = 'למדריך המלא לבחירת מכשיר גלי הלם לקליניקה'
PS_FAQ_Q = 'מה קובע את המחיר של PowerShocker LGT-2500S PLUS?'
PS_FAQ_A = (
    'המחיר נקבע לפי התצורה, ראשי האפליקטור והמוליכים, ההדרכה הקלינית '
    'והאחריות והשירות הטכני בישראל. אין באתר מחירון. להצעת מחיר מותאמת '
    'התקשרו לעמירם 050-917-6111 או לאינה 054-936-9742. להשוואה מלאה בין '
    'מכשיר רדיאלי למכשירים ממוקדים ראו את מדריך הבחירה באתר.'
)

ESWT_MODELS = (
    '<!-- eswt-models:start -->'
    '<a href="/product/emfocus-v" class="bg-card rounded-2xl border border-border/50 p-6 block hover:shadow-lg transition-shadow">'
    '<span class="flex items-center justify-center aspect-[4/3] mb-4 rounded-xl" style="background-color: rgb(232, 238, 245);">'
    '<img loading="lazy" decoding="async" width="1600" height="997" src="/assets/img/emfocus-v-hero-transparent.webp" alt="EMFOCUS V" class="w-auto h-auto max-w-full max-h-full object-contain"></span>'
    '<h3 class="text-base font-bold mb-2" style="color: rgb(11, 94, 215);">EMFOCUS V – גלי הלם ממוקדים (חדש)</h3>'
    '<p class="text-sm text-muted-foreground leading-relaxed">אלקטרומגנטי, צימוד מים. תדר <bdi dir="ltr">1–10</bdi> הרץ, עומק מוקד 65 מ״מ ועומק טיפול עד 120 מ״מ, בלי פדי ג׳ל, 29 פרוטוקולים.</p></a>'
    '<a href="/product/piezonia" class="bg-card rounded-2xl border border-border/50 p-6 block hover:shadow-lg transition-shadow">'
    '<span class="flex items-center justify-center aspect-[4/3] mb-4 rounded-xl" style="background-color: rgb(232, 238, 245);">'
    '<img loading="lazy" decoding="async" width="1600" height="1000" src="/assets/img/piezonia-black-hero-transparent.webp" alt="PIEZONIA שחור" class="w-auto h-auto max-w-full max-h-full object-contain"></span>'
    '<h3 class="text-base font-bold mb-2" style="color: rgb(11, 94, 215);">PIEZONIA – גלי הלם ממוקדים פיאזואלקטריים (חדש)</h3>'
    '<p class="text-sm text-muted-foreground leading-relaxed">דגם PZO-G1 בגימור שחור. עומק <bdi dir="ltr">0–65</bdi> מ״מ עם 7 פדי ג׳ל, מסך 13.3 אינץ׳, ו־5,000,000 פולסים לידית.</p></a>'
    '<!-- eswt-models:end -->'
)
ESWT_BLOCK = (
    '<!-- eswt-block:start --><section class="py-12 bg-secondary/30"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">'
    '<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" style="color: rgb(11, 94, 215);">EMFOCUS V ו-PIEZONIA</h2>'
    '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-4 max-w-4xl mx-auto">שני מכשירי גלי הלם ממוקדים נוספים אצל איי גרופ. הנתונים לקוחים ממדריכי המשתמש. אין בעמוד הזה מחירון.</p>'
    '<div class="overflow-x-auto max-w-5xl mx-auto bg-card rounded-2xl border border-border/50"><table class="w-full text-sm text-muted-foreground"><thead><tr class="bg-secondary/40">'
    '<th class="p-3 text-right font-bold" style="color: rgb(11, 94, 215);"></th>'
    '<th class="p-3 text-right font-bold" style="color: rgb(11, 94, 215);">EMFOCUS V</th>'
    '<th class="p-3 text-right font-bold" style="color: rgb(11, 94, 215);">PIEZONIA</th></tr></thead><tbody>'
    '<tr class="border-t border-border/50"><td class="p-3 align-top">טכנולוגיה</td><td class="p-3 align-top">ממוקד אלקטרומגנטי, צימוד מים</td><td class="p-3 align-top">ממוקד פיאזואלקטרי, דגם PZO-G1</td></tr>'
    '<tr class="border-t border-border/50"><td class="p-3 align-top">שליטה בעומק</td><td class="p-3 align-top">מפלס המים בבלדר, בלי פדי ג׳ל</td><td class="p-3 align-top">7 פדי ג׳ל, <bdi dir="ltr">0–65</bdi> מ״מ</td></tr>'
    '<tr class="border-t border-border/50"><td class="p-3 align-top">עומק</td><td class="p-3 align-top">מוקד 65 מ״מ, טיפול עד 120 מ״מ</td><td class="p-3 align-top">מוקד <bdi dir="ltr">0–65</bdi> מ״מ</td></tr>'
    '<tr class="border-t border-border/50"><td class="p-3 align-top">תדר</td><td class="p-3 align-top"><bdi dir="ltr">1–10</bdi> הרץ</td><td class="p-3 align-top"><bdi dir="ltr">1–10</bdi> הרץ</td></tr>'
    '<tr class="border-t border-border/50"><td class="p-3 align-top">מסך</td><td class="p-3 align-top">מגע, הגודל לא מצוין במדריך</td><td class="p-3 align-top">מגע 13.3 אינץ׳</td></tr>'
    '<tr class="border-t border-border/50"><td class="p-3 align-top">בולט במדריך</td><td class="p-3 align-top">29 פרוטוקולים, שני מתכלים</td><td class="p-3 align-top">עוצמה <bdi dir="ltr">1–20</bdi>, 3 מצבים, ידית ל־5,000,000 פולסים</td></tr>'
    '<tr class="border-t border-border/50"><td class="p-3 align-top">עמוד</td><td class="p-3 align-top"><a href="/product/emfocus-v" class="underline" style="color: rgb(11, 94, 215);">EMFOCUS V</a></td>'
    '<td class="p-3 align-top"><a href="/product/piezonia" class="underline" style="color: rgb(11, 94, 215);">PIEZONIA</a></td></tr>'
    '</tbody></table></div></div></section><!-- eswt-block:end -->'
)
ESWT_REL = (
    '<!-- eswt-rel:start -->'
    '<a href="/product/emfocus-v" class="inline-block rounded-full border border-border/60 px-4 py-2 text-sm hover:bg-primary/10" style="color: rgb(11, 94, 215);">EMFOCUS V</a>'
    '<a href="/product/piezonia" class="inline-block rounded-full border border-border/60 px-4 py-2 text-sm hover:bg-primary/10" style="color: rgb(11, 94, 215);">PIEZONIA</a>'
    '<!-- eswt-rel:end -->'
)
ESWT_FAQ_OLD = 'במכשיר ממוקד (כמו Ultrawave LGT-2620 ו-LGT-2520GP) מחולל אלקטרומגנטי מרכז את האנרגיה בנקודת מוקד בעומק הרקמה.'
ESWT_FAQ_EXTRA = ' בנוסף, איי גרופ מציעה את EMFOCUS V, גלי הלם ממוקדים אלקטרומגנטיים עם שליטת עומק במפלס המים, ואת PIEZONIA, גלי הלם ממוקדים פיאזואלקטריים בגימור שחור.'


def rd(path):
    return Path(path).read_text(encoding='utf-8')


def wr(path, html, old):
    if html != old:
        Path(path).write_text(html, encoding='utf-8')
        return True
    return False


def restore_eswt_hub():
    path = 'shockwave-devices.html'
    old = h = rd(path)
    h = re.sub(r'<!-- eswt-models:start -->.*?<!-- eswt-models:end -->', '', h, flags=re.S)
    h = re.sub(r'<!-- eswt-block:start -->.*?<!-- eswt-block:end -->', '', h, flags=re.S)
    h = re.sub(r'<!-- eswt-rel:start -->.*?<!-- eswt-rel:end -->', '', h, flags=re.S)
    anchor = 'למבנים שטחיים ולאזורים רחבים.</p></a>'
    if h.count(anchor) != 1:
        raise SystemExit(f'hub model anchor count {h.count(anchor)}')
    h = h.replace(anchor, anchor + ESWT_MODELS, 1)
    h2 = '<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" style="color: rgb(11, 94, 215);">השוואה בין מכשירי גלי הלם</h2>'
    if h.count(h2) != 1:
        raise SystemExit('hub comparison heading missing')
    h = h.replace(h2, ESWT_BLOCK + h2, 1)
    if ESWT_FAQ_EXTRA not in h:
        if h.count(ESWT_FAQ_OLD) < 1:
            raise SystemExit('hub focused-wave FAQ sentence missing')
        h = h.replace(ESWT_FAQ_OLD, ESWT_FAQ_OLD + ESWT_FAQ_EXTRA)
    def add_items(m):
        data = json.loads(m.group(1))
        names = {it['name'] for it in data['itemListElement']}
        extra = [('EMFOCUS V', 'https://i-group.co.il/product/emfocus-v'),
                 ('PIEZONIA', 'https://i-group.co.il/product/piezonia')]
        for name, url in extra:
            if name not in names:
                data['itemListElement'].append({
                    '@type': 'ListItem',
                    'position': len(data['itemListElement']) + 1,
                    'name': name,
                    'url': url,
                })
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
    if '"name": "EMFOCUS V"' not in h and '"name":"EMFOCUS V"' not in h:
        h, n = re.subn(
            r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "ItemList".*?\})</script>',
            add_items, h, count=1)
        if n != 1:
            raise SystemExit('hub ItemList JSON-LD missing')
    key = 'aria-label="מוצרים קשורים"'
    i = h.find(key)
    if i < 0:
        raise SystemExit('hub related nav missing')
    j = h.find('</nav>', i)
    h = h[:j] + ESWT_REL + h[j:]
    return wr(path, h, old)


def ps_compare_html():
    rows = [
        ['סוג גל', 'רדיאלי', 'ממוקד', 'ממוקד'],
        ['מחולל', 'פנאומטי, דו-ערוצי', 'אלקטרומגנטי', 'אלקטרומגנטי'],
        ['פיזור האנרגיה', 'חזקה בנקודת המגע ומתפזרת לשטח רחב', 'מתכנסת לנקודת מוקד בעומק הרקמה', 'מתכנסת לנקודת מוקד בעומק הרקמה'],
        ['מתאים במיוחד ל', 'מבנים שטחיים, אזורים רחבים ונקודות טריגר', 'מבנים עמוקים וטיפול מדויק בנקודה', 'טיפול מדויק בעומק הרקמה'],
        ['עמוד', 'זהו העמוד',
         f'<a href="/product/ultrawave-lgt-2620" class="underline" {C}>Ultrawave LGT-2620</a>',
         f'<a href="https://focused.i-group.co.il/" class="underline" {C}>LGT-2520GP</a>'],
    ]
    head = ['', 'PowerShocker LGT-2500S PLUS', 'Ultrawave LGT-2620', 'LGT-2520GP']
    th = ''.join(f'<th class="p-3 text-right font-bold" {C}>{h}</th>' for h in head)
    tr = ''.join(
        '<tr class="border-t border-border/50">' + ''.join(f'<td class="p-3 align-top">{c}</td>' for c in r) + '</tr>'
        for r in rows)
    table = (
        '<div class="overflow-x-auto max-w-5xl mx-auto bg-card rounded-2xl border border-border/50">'
        f'<table class="w-full text-sm text-muted-foreground"><thead><tr class="bg-secondary/40">{th}</tr></thead>'
        f'<tbody>{tr}</tbody></table></div>'
    )
    return (
        f'<!-- {MARK_PS}:start -->'
        '<section class="py-12 bg-secondary/30" id="ps-compare">'
        '<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">'
        f'<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" {C}>PowerShocker מול מכשירי גלי הלם ממוקדים</h2>'
        '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-4 max-w-4xl mx-auto">'
        'PowerShocker LGT-2500S PLUS הוא מכשיר גלי הלם רדיאלי. Ultrawave LGT-2620 ו-LGT-2520GP הם מכשירי גלי הלם ממוקדים. '
        'הטבלה משווה סוג גל ושימוש קליני, בלי מחירים.</p>'
        + table +
        '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-4 max-w-4xl mx-auto mt-4">'
        f'<a href="/shockwave-devices" class="underline" {C}>{HUB_LINK}</a>.</p>'
        '</div></section>'
        f'<!-- {MARK_PS}:end -->'
    )


def patch_powershocker():
    path = 'product/powershocker-lgt-2500s-plus.html'
    old = h = rd(path)
    h = re.sub(rf'<!-- {MARK_PS}:start -->.*?<!-- {MARK_PS}:end -->', '', h, flags=re.S)
    marker = '<!-- yt-focused-vs-radial:end -->'
    if marker not in h:
        raise SystemExit('PowerShocker video marker missing')
    h = h.replace(marker, marker + ps_compare_html(), 1)

    faq_html = (
        f'<details class="border-b border-sky-100 last:border-b-0">'
        f'<summary class="py-4 text-sm font-semibold text-sky-900 cursor-pointer">{PS_FAQ_Q}</summary>'
        f'<p class="pb-4 text-sm text-slate-600 leading-relaxed">{PS_FAQ_A} '
        f'<a href="/shockwave-devices" class="underline">{HUB_LINK}</a>.</p></details>'
    )
    if f'<summary class="py-4 text-sm font-semibold text-sky-900 cursor-pointer">{PS_FAQ_Q}</summary>' not in h:
        needle = 'המטפל מתאים את הלחץ והתדר בהדרגה לרמת הסבילות של המטופל.</p></details>'
        if needle not in h:
            raise SystemExit('PowerShocker FAQ anchor missing')
        h = h.replace(needle, needle + faq_html, 1)

    def add_faq(m):
        data = json.loads(m.group(1))
        if data.get('@type') != 'FAQPage':
            return m.group(0)
        names = [q.get('name') for q in data.get('mainEntity', [])]
        if PS_FAQ_Q not in names:
            data['mainEntity'].append({
                '@type': 'Question',
                'name': PS_FAQ_Q,
                'acceptedAnswer': {'@type': 'Answer', 'text': PS_FAQ_A + ' ' + HUB_LINK + '.'},
            })
            return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
        return m.group(0)

    h, n = re.subn(
        r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "FAQPage".*?\})</script>',
        add_faq, h, count=1)
    if n != 1:
        raise SystemExit('PowerShocker FAQPage JSON-LD missing')
    # titles/H1 stay model-specific
    if '<title>מכשיר גלי הלם רדיאלי לקליניקה – PowerShocker LGT-2500S | איי גרופ</title>' not in h:
        raise SystemExit('PowerShocker title changed unexpectedly')
    if 'PowerShocker LGT-2500S PLUS' not in h:
        raise SystemExit('PowerShocker H1 missing')
    return wr(path, h, old)


def fix_upload_dates():
    changed = []
    bare = re.compile(r'"uploadDate":\s*"(\d{4}-\d{2}-\d{2})"')
    files = [
        'shockwave-devices.html',
        'shockwave-therapy.html',
        'product/ultrawave-lgt-2620.html',
        'product/powershocker-lgt-2500s-plus.html',
        'blog/what-is-shockwave-therapy.html',
        'blog/focused-vs-radial-shockwave.html',
    ]
    for path in files:
        old = h = rd(path)
        h = bare.sub(lambda m: f'"uploadDate": "{UPLOAD_DATE}"' if m.group(1) == '2026-11-27' else m.group(0), h)
        h = h.replace('"uploadDate": "2026-11-27"', f'"uploadDate": "{UPLOAD_DATE}"')
        if wr(path, h, old):
            changed.append(path)
    return changed


def bump_sitemap():
    changed = False
    for path in ['sitemap.xml', 'tools/seo/production/sitemap.xml']:
        if not os.path.exists(path):
            continue
        old = sm = rd(path)
        for loc in [
            '/shockwave-devices',
            '/product/powershocker-lgt-2500s-plus',
            '/product/ultrawave-lgt-2620',
            '/shockwave-therapy',
            '/blog/what-is-shockwave-therapy',
            '/blog/focused-vs-radial-shockwave',
        ]:
            sm = re.sub(
                r'(<loc>https://i-group\.co\.il' + re.escape(loc) + r'</loc><lastmod>)[^<]+',
                r'\g<1>' + TODAY,
                sm,
            )
        if wr(path, sm, old):
            changed = True
    return changed


def bump_llms():
    path = 'llms.txt'
    old = t = rd(path)
    t = t.replace(
        '- מכשירי גלי הלם: https://i-group.co.il/shockwave-devices',
        '- מכשיר גלי הלם לקליניקה – מכירה, הדגמה והשוואה: https://i-group.co.il/shockwave-devices',
    )
    return wr(path, t, old)


def main():
    changed = []
    if restore_eswt_hub():
        changed.append('shockwave-devices.html')
    if patch_powershocker():
        changed.append('product/powershocker-lgt-2500s-plus.html')
    changed.extend(fix_upload_dates())
    if bump_sitemap():
        changed.append('sitemap.xml')
    if bump_llms():
        changed.append('llms.txt')
    print('\n'.join(changed) if changed else 'no changes')
    print(len(changed), 'files')


if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    main()
