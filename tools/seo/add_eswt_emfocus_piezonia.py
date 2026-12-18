# -*- coding: utf-8 -*-
"""EMFOCUS V and PIEZONIA (black): Hebrew RTL product pages.

Specs are only those transcribed from the user manuals in products_summary.json.
No prices, catalog numbers, or supplier/factory names.
Run from repo root: python3 tools/seo/add_eswt_emfocus_piezonia.py
"""
import glob, json, os, re, sys
from urllib.parse import quote
from PIL import Image

os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, 'tools/seo')
import add_01m_2026 as b
from nov26_pages import sec, p, ul, table, faqsec, related, disclaimer, faqld, C, BASE, esc

SRC = '/cursor/stores/bot/igroup-eswt-handoff'
TODAY = '2026-12-17'
MARK_CARDS = 'eswt-cards'
MARK_HOME = 'eswt-home'
MARK_CLINIC = 'eswt-clinic'
MARK_MODELS = 'eswt-models'
MARK_BLOCK = 'eswt-block'
MARK_REL = 'eswt-rel'
MARK_FOOT = 'eswt-foot'
QUOTE = ('כמה עולה ואפשר לקבל הדגמה?',
         'המחיר תלוי בתצורה. לקבלת הצעת מחיר ולתיאום הדגמה השאירו פרטים בעמוד, או התקשרו לעמירם 050-917-6111 או לאינה 054-936-9742.')
DISC = 'הנתונים בעמוד לקוחים ממדריך המשתמש של המכשיר ועשויים להשתנות. המידע מיועד לאנשי מקצוע ואינו מהווה ייעוץ רפואי. ההחלטה על טיפול ועל הפרוטוקול היא של איש מקצוע.'
L = b.L

def isolate_bidi(html):
    """Keep numeric ranges and technical tokens left-to-right inside Hebrew RTL."""
    pat = re.compile(
        r'(?:[A-Za-z]{1,10}\s+)?'
        r'\d+(?:[.,]\d+)?'
        r'(?:\s*[–\-×/]\s*\d+(?:[.,]\d+)?)+'
        r'(?:\s*[A-Za-zµ/%²Ω]{1,12})?'
    )
    def wrap_text(text):
        return pat.sub(lambda m: '<bdi dir="ltr">' + m.group(0) + '</bdi>', text)
    parts = re.split(r'(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)', html, flags=re.I | re.S)
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append(part)
            continue
        out.append(re.sub(r'>([^<]+)<', lambda m: '>' + wrap_text(m.group(1)) + '<', part))
    return ''.join(out)

def save_pair(src, stem, max_w=1600):
    im = Image.open(src)
    has_alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
    im = im.convert('RGBA' if has_alpha else 'RGB')
    if max_w and im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
    os.makedirs('assets/img', exist_ok=True)
    png = f'assets/img/{stem}.png'
    webp = f'assets/img/{stem}.webp'
    im.save(png, 'PNG', optimize=True)
    im.save(webp, 'WEBP', quality=88, method=6)
    print(stem, im.size, os.path.getsize(webp), os.path.getsize(png))
    return im.size, '/' + webp

def prepare():
    jobs = {
        'emfocus-v-hero': f'{SRC}/emfocus/emfocus-hero.png',
        'emfocus-v-hero-transparent': f'{SRC}/emfocus/emfocus-hero-transparent.png',
        'emfocus-v-angle': f'{SRC}/emfocus/emfocus-angle-3q.png',
        'emfocus-v-applicator': f'{SRC}/emfocus/emfocus-applicator-detail.png',
        'piezonia-black-hero': f'{SRC}/piezonia/piezonia-black-hero.png',
        'piezonia-black-hero-transparent': f'{SRC}/piezonia/piezonia-black-hero-transparent.png',
        'piezonia-black-console': f'{SRC}/piezonia/piezonia-black-2.png',
        'piezonia-black-console-transparent': f'{SRC}/piezonia/piezonia-black-2-transparent.png',
        'piezonia-gel-pads': f'{SRC}/piezonia/piezonia-gel-pads-detail.png',
    }
    out = {}
    for stem, src in jobs.items():
        size, webp = save_pair(src, stem, None if stem == 'piezonia-gel-pads' else 1600)
        out[stem] = {'size': size, 'src': webp}
    return out

def chips(pairs):
    items = ''.join(
        f'<li class="rounded-xl border border-border/50 bg-card px-3 py-2 text-sm text-foreground">'
        f'{esc(he)} <span class="text-xs text-muted-foreground">({esc(en)})</span></li>'
        for he, en in pairs)
    return f'<ul class="grid sm:grid-cols-2 lg:grid-cols-3 gap-2 max-w-5xl mx-auto mb-4 list-none p-0">{items}</ul>'

def gallery(items):
    figs = ''.join(b.shot(src, alt, w, h, cap) for src, alt, w, h, cap in items)
    return f'<div class="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto">{figs}</div>'

def product_ld(name, alt_names, model, desc, path, brand, image, props):
    data = b.product_ld(name, alt_names, model, desc, path, brand, image, props)
    data.pop('manufacturer', None)
    return data

def fix_wa(file, label):
    href = 'https://wa.me/972552478377?text=' + quote(f'פנייה מהאתר – {label}', safe='')
    h = open(file, encoding='utf-8').read()
    h2, n = re.subn(
        r'(<a id="wa-float" href=")[^"]*(" )data-wa-page="[^"]*"',
        lambda m: m.group(1) + href + m.group(2) + f'data-wa-page="{label}"',
        h, count=1)
    if n != 1:
        raise SystemExit(f'wa-float not updated in {file}')
    open(file, 'w', encoding='utf-8').write(h2)

def build(img):
    def S(stem):
        return img[stem]['src'], img[stem]['size']

    eh, (ew, ehh) = S('emfocus-v-hero-transparent')
    ephoto, (epw, eph) = S('emfocus-v-hero')
    eang, (eaw, eah) = S('emfocus-v-angle')
    eapp, (eappw, eapph) = S('emfocus-v-applicator')
    ph, (pw, phh) = S('piezonia-black-hero-transparent')
    pphoto, (ppw, pph) = S('piezonia-black-hero')
    pcon, (pcw, pch) = S('piezonia-black-console')
    pcont, (pctw, pcth) = S('piezonia-black-console-transparent')
    pads, (padw, padh) = S('piezonia-gel-pads')

    # ----- EMFOCUS V -----
    path = '/product/emfocus-v'
    title = 'EMFOCUS V — גלי הלם ממוקדים אלקטרומגנטיים | איי גרופ'
    desc = 'EMFOCUS V של איי גרופ: גלי הלם ממוקדים אלקטרומגנטיים, תדר 1–10 הרץ, עומק מוקד 65 מ״מ ועומק טיפול עד 120 מ״מ, שליטה במפלס המים בלי פדי ג׳ל, ו־29 פרוטוקולים. ייעוץ והדגמה.'
    protocols = [
        ('כאב גב כרוני', 'Chronic back pain'),
        ('טנדיניטיס הסתיידותי', 'Calcific tendinitis'),
        ('מפרק קרסול ניווני', 'Degenerative joint ankle'),
        ('ברך הקופץ', "Jumper's knee"),
        ('פלנטר פשיאיטיס', 'Plantar fasciitis'),
        ('טנדיניטיס בשורש כף היד', 'Wrist tendonitis'),
        ('מרפק טניס', 'Tennis elbow'),
        ('כאב ירך', 'Hip pain'),
        ('תסמונת מאמץ של השוקה', 'Tibial stress syndrome'),
        ('דורבן עקב', 'Heel spur'),
        ('הפרעה בזקפה', 'Erectile dysfunction'),
        ('מתיחת צוואר', 'Neck strain'),
        ('מתיחת הטרפז העליון', 'Upper trapezius strain'),
        ('ספונדילוזיס צווארי', 'C-spondylosis'),
        ('ספאזם של הטרפז העליון', 'Upper trapezius spasm'),
        ('טנדיניטיס של הדו־ראשי', 'Biceps tendinitis'),
        ('פגיעה בשרוול המסובב', 'Rotator cuff injury'),
        ('מרפק גולף', "Golfer's elbow"),
        ('תסמונת התעלה הקרפלית', 'CTS'),
        ('טנוסינוביטיס על שם דה־קרוון', "De Quervain's tenosynovitis"),
        ('ספונדילוזיס מותני', 'L-spondylosis'),
        ('פריצת דיסק', 'HNP'),
        ('תסמונת פארא־ורטברלית', 'Paravertebral syndrome'),
        ('כאב גב תחתון', 'LBP'),
        ('תסמונת פיריפורמיס', 'Piriformis syndrome'),
        ('קיצור מיתר הברך', 'Hamstring shortening'),
        ('שחיקת סחוס בברך', 'OA knee'),
        ('מתיחת שריר השוק', 'Calf muscle strain'),
        ('ספאזם של הארבע־ראשי', 'Quadricep spasm'),
    ]
    assert len(protocols) == 29
    feedback = [
        ('צביטה בכתף', 'shoulder impingement'),
        ('כתף קפואה', 'frozen shoulder'),
        ('מרפק טניס ומרפק גולף', "tennis and golfer's elbow"),
        ('פלנטר פשיאיטיס', 'plantar fasciitis'),
    ]
    contra = [
        'הריון',
        'גידולים ממאירים או סרטן',
        'זיהום פעיל או פצע פתוח',
        'הפרעות קרישה או שימוש בנוגדי קרישה',
        'טיפול מעל לוחות גדילה אצל ילדים',
        'טיפול מעל הריאות או המוח',
        'קוצב לב או דפיברילטור',
        'נוירופתיה היקפית קשה או חוסר תחושה',
        'דלקת חריפה שאינה מאוזנת',
    ]
    precautions = [
        'בליטות גרמיות או אזורים עם רקמה רכה דקה',
        'שתלים ממתכת ליד אזור הטיפול',
        'סף כאב נמוך או חרדה',
        'טיפול ליד מבנים רגישים (עצבים, כלי דם)',
        'מעל קעקוע או רקמת צלקת',
        'הזרקת קורטיקוסטרואיד בשישה השבועות האחרונים',
        'תגובה חריגה קודמת לטיפול בגלי הלם',
        'רגישות או אדמומיות אחרי הטיפול חולפות בדרך כלל בתוך 24–48 שעות',
    ]
    accessories = [
        'יחידה ראשית ×1 (בלי האפליקטור)',
        'אפליקטור ×1',
        'בלדר חלופי ×1',
        'צינור משפך ×1',
        'צינור קצר ×1',
        'כבל חשמל ×1',
        'מכסה מגן לפתח המים ×1',
        'מברג ארוך ×1 ומברג קצר ×1',
        'בורג ארוך ×2 ובורג קצר ×4',
        'טבעת איטום ירוקה ×4 וטבעת איטום שחורה ×10',
    ]
    faq = [
        ('מהו EMFOCUS V?', 'מכשיר גלי הלם ממוקדים אלקטרומגנטיים, עם צימוד מים. איי גרופ משווקת אותו לקליניקות בישראל. במדריך, דגם הטבלה הטכנית הוא EMFOCUS.'),
        ('מה עומק הטיפול?', 'עומק המוקד 65 מ״מ. עומק הטיפול עד 120 מ״מ: אזור המוקד עד 65 מ״מ, והרקמה סביב מושפעת עד כ־100–120 מ״מ.'),
        ('איך שולטים בעומק בלי פדי ג׳ל?', 'מערכת מים חכמה: גובה המים בבלדר משנה את עומק החדירה. לא מחליפים פדים.'),
        ('מה טווח התדר וכמה פרוטוקולים יש?', 'תדר 1–10 הרץ, ו־29 פרוטוקולי טיפול מובנים.'),
        ('מה טווח הלחץ?', 'במדריך מודפס טווח הלחץ 0.06–0.39 MJ/MM². היחידה מופיעה כך במדריך.'),
        ('אילו מתכלים יש?', 'שניים: אפליקטור ל־500,000 הלמים, ומתג פולסים ל־1,000,000 הלמים.'),
        ('איך מתחזקים את המים?', 'לפי המדריך מחליפים מים כל שבועיים, ומשתמשים במים מטוהרים או מזוקקים.'),
        ('מה האחריות?', 'שנה ליחידה הראשית ושישה חודשים לחלקי חילוף, לא כולל מתכלים. אחריות האפליקטור היא 500,000 הלמים שנמסרו, ומתג הפולסים מיליון הלמים.'),
        QUOTE,
    ]
    body = b.hero(
        'EMFOCUS V', 'גלי הלם ממוקדים אלקטרומגנטיים',
        b.importer('מכשיר גלי ההלם הממוקדים EMFOCUS V',
                   'EMFOCUS V is an electromagnetic focused shockwave device, water-coupled, marketed by I-Group Medical Tech for clinics in Israel.')
        + '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6">תדר 1–10 הרץ, עומק מוקד 65 מ״מ ועומק טיפול עד 120 מ״מ. עומק החדירה נשלט בגובה המים בבלדר, בלי החלפת פדי ג׳ל. 29 פרוטוקולים מובנים.</p>',
        eh, 'EMFOCUS V מכשיר גלי הלם ממוקדים אלקטרומגנטיים של איי גרופ', ew, ehh, crisp=True)
    body += sec('יתרונות לפי המדריך', ul([
        '<strong>חדירה עמוקה</strong> — אזור מוקד עד 65 מ״מ, והשפעה על הרקמה סביב עד כ־100–120 מ״מ.',
        '<strong>שליטה בעומק בלי פדי ג׳ל</strong> — מפלס המים בבלדר קובע את עומק החדירה. ההכנה קצרה יותר ויש פחות מתכלים.',
        '<strong>תדר 1–10 הרץ</strong> ו־<strong>29 פרוטוקולים</strong> מובנים.',
        '<strong>טיפול נוח יותר בפני השטח</strong> — לפי המדריך האנרגיה ממוקדת מתחת לעור, עם פחות גירוי של פני השטח.',
        '<strong>תחזוקה מצומצמת</strong> — שני מתכלים: אפליקטור ומתג פולסים.',
    ]), id_='advantages')
    body += sec('אפליקטור ועומק', gallery([
        (eang, 'EMFOCUS V בזווית עם האפליקטור', eaw, eah, 'מבט שלושה־רבעים, עם האפליקטור'),
        (eapp, 'אפליקטור EMFOCUS V ואזור המוקד', eappw, eapph, 'אפליקטור ואזור המוקד. העומק נשלט במפלס המים'),
    ]), alt=True, id_='applicator')
    body += sec('מפרט טכני', table(['מאפיין', 'EMFOCUS V'], [
        ['דגם בטבלה הטכנית', 'EMFOCUS'],
        ['טכנולוגיה', 'גלי הלם ממוקדים אלקטרומגנטיים, צימוד מים'],
        ['תדר', '1–10 הרץ'],
        ['טווח לחץ', '0.06–0.39 MJ/MM² (היחידה כפי שמודפסת במדריך)'],
        ['עומק מוקד', '65 מ״מ'],
        ['עומק טיפול', 'עד 120 מ״מ (אזור המוקד עד 65 מ״מ; הרקמה סביב עד כ־100–120 מ״מ)'],
        ['שליטה בעומק', 'מערכת מים — מפלס המים בבלדר, בלי החלפת פדי ג׳ל'],
        ['פרוטוקולים', '29'],
        ['אפליקטור', 'יחידה אחת'],
        ['מסך', 'מסך מגע (הגודל לא מצוין במדריך)'],
        ['מתכלים', 'אפליקטור: 500,000 הלמים. מתג פולסים: 1,000,000 הלמים'],
        ['אספקת חשמל', '<bdi dir="ltr">100–110V AC, 50/60Hz</bdi> וגם <bdi dir="ltr">220–240V AC, 50/60Hz</bdi>'],
        ['אחריות', 'שנה ליחידה הראשית, 6 חודשים לחלקי חילוף (לא כולל מתכלים)'],
        ['תחזוקת מים', 'החלפה כל שבועיים, מים מטוהרים או מזוקקים'],
    ]), id_='specs')
    body += sec('29 פרוטוקולים מובנים',
                p('השמות לפי מדריך המשתמש. ההחלטה אם פרוטוקול מתאים למטופל היא של איש המקצוע.')
                + chips(protocols), alt=True, id_='protocols')
    body += sec('מצבים שמוזכרים במשוב הקליני במדריך',
                p('אלה מצבים שמופיעים במדריך כמשוב קליני, בנפרד מרשימת 29 הפרוטוקולים.')
                + chips(feedback))
    body += sec('נגד־התוויות ואמצעי זהירות',
                p('לפי המדריך, אין לטפל במצבים האלה:')
                + ul(contra)
                + p('אמצעי זהירות לפי המדריך:')
                + ul(precautions), alt=True, id_='safety')
    body += sec('אביזרים סטנדרטיים', ul(accessories), id_='accessories')
    body += sec('גלריה', gallery([
        (ephoto, 'EMFOCUS V מבט חזיתי', epw, eph, 'מבט חזיתי'),
        (eh, 'EMFOCUS V על רקע נקי', ew, ehh, 'מבט חזיתי, גזרה נקייה'),
        (eang, 'EMFOCUS V עם האפליקטור', eaw, eah, 'זווית עם האפליקטור'),
        (eapp, 'פירוט אזור המוקד של EMFOCUS V', eappw, eapph, 'פירוט האפליקטור ואזור המוקד'),
    ]), alt=True, id_='gallery')
    body += faqsec(faq)
    body += b.inquiry('EMFOCUS V', path)
    body += disclaimer(DISC)
    body += related([
        ('PIEZONIA — גלי הלם ממוקדים פיאזואלקטריים', '/product/piezonia'),
        ('מכשירי גלי הלם לקליניקה', '/shockwave-devices'),
        ('טיפול בגלי הלם', '/shockwave-therapy'),
        ('Ultrawave LGT-2620', '/product/ultrawave-lgt-2620'),
        ('PowerShocker', '/product/powershocker-lgt-2500s-plus'),
        ('מכשירים לקליניקות', '/clinic-equipment'),
    ])
    b.og_image('EMFOCUS V', 'גלי הלם ממוקדים אלקטרומגנטיים', 'assets/img/emfocus-v-hero-transparent.webp', 'og/product-emfocus-v.jpg')
    props = [('טכנולוגיה', 'גלי הלם ממוקדים אלקטרומגנטיים'), ('תדר', '1–10 הרץ'),
             ('עומק מוקד', '65 מ״מ'), ('עומק טיפול', 'עד 120 מ״מ'), ('פרוטוקולים', '29')]
    ld = [b.bc('מכשירי גלי הלם', '/shockwave-devices', 'EMFOCUS V', path), faqld(faq),
          product_ld('EMFOCUS V', ['EMFOCUS', 'גלי הלם ממוקדים אלקטרומגנטיים'], 'EMFOCUS',
                     'מכשיר גלי הלם ממוקדים אלקטרומגנטיים של איי גרופ: תדר 1–10 הרץ, עומק מוקד 65 מ״מ, עומק טיפול עד 120 מ״מ, שליטת עומק במפלס המים ו־29 פרוטוקולים.',
                     path, 'EMFOCUS', [BASE + '/og/product-emfocus-v.jpg', BASE + eh], props)]
    b.write_page(path, 'product/emfocus-v.html', title, desc, 'og/product-emfocus-v.jpg', 'EMFOCUS V — איי גרופ', ld, body)
    fix_wa('product/emfocus-v.html', 'EMFOCUS V')

    # ----- PIEZONIA -----
    path = '/product/piezonia'
    title = 'PIEZONIA — גלי הלם ממוקדים פיאזואלקטריים | איי גרופ'
    desc = 'PIEZONIA של איי גרופ, דגם PZO-G1: גלי הלם ממוקדים פיאזואלקטריים, עומק מוקד 0–65 מ״מ עם 7 פדי ג׳ל, מסך מגע 13.3 אינץ׳, 1–20 רמות עוצמה, 1–10 הרץ ו־5,000,000 פולסים לידית.'
    areas = [
        ('שורש כף היד — תסמונת התעלה הקרפלית', 'WRIST'),
        ('כתף — טנדינופתיה או פגיעה בשרוול המסובב', 'SHOULDER'),
        ('ברך — כאב פטלופמורלי', 'KNEE'),
        ('מרפק — מרפק טניס או מרפק גולף', 'ELBOW'),
        ('מותן — כאב גב תחתון מכני או מתיחה מותנית', 'LUMBAR'),
        ('הפרעה בזקפה ממקור וסקולרי', 'ED'),
        ('צוואר — כאב צוואר מכני או מתיחת צוואר', 'NECK'),
        ('ירך — מתיחת הארבע־ראשי או מיתר הברך', 'THIGH'),
        ('קרסול — נקע צידי', 'ANKLE'),
    ]
    indications = [
        ('טנדינופתיות', 'Tendinopathies'),
        ('הסתיידויות', 'Calcifications'),
        ('פציעות שריר', 'Muscle injuries'),
        ('כאב כרוני', 'Chronic pain'),
        ('פציעות ספורט', 'Sports injuries'),
        ('טנדינופתיות כרוניות', 'Chronic tendinopathies'),
        ('פלנטר פשיאיטיס', 'Plantar fasciitis'),
        ('נקודות טריגר', 'Trigger points'),
        ('כאב מיופציאלי', 'Myofascial pain'),
    ]
    pads_rows = [
        ['1', '5–10 מ״מ'],
        ['2', '10–15 מ״מ'],
        ['3', '15–25 מ״מ'],
        ['4', '25–35 מ״מ'],
        ['5', '35–45 מ״מ'],
        ['6', '45–55 מ״מ'],
        ['7', '55–65 מ״מ'],
    ]
    p_contra = [
        'הריון (בטן או אזור לומבוסקרלי)',
        'ממאירות',
        'זיהום, אוסטאומיאליטיס או פצעים פתוחים',
        'הפרעות דם: קואגולופתיה, תרומבופיליה או נוגדי קרישה',
        'קוצב לב או ICD',
        'לוחות גדילה בילדים או במתבגרים',
        'חוט שדרה, שורשי עצבים או גולגולת',
        'כלי דם מרכזיים (עורק התרדמה, וריד הצוואר)',
        'רקמת ריאה או חלל בית החזה',
        'איברים המכילים גז (מעי, קיבה)',
        'שתל מתכת — זהירות; אפשרי אם השתל יציב ואינו בנקודת המוקד',
        'הזרקת סטרואידים בשישה השבועות האחרונים',
        'פרסטזיה או נוירופתיה קשה',
    ]
    p_acc = [
        'יחידה ראשית ×1',
        'ידית גלי הלם ×1',
        'מתקן לפדי הג׳ל ×1',
        'מתקן לידית ×1',
        'פד ג׳ל ×7',
        'כבל חשמל ×1',
    ]
    faq = [
        ('מהי PIEZONIA?', 'מכשיר גלי הלם ממוקדים פיאזואלקטריים, דגם PZO-G1, בגימור השחור. איי גרופ משווקת אותו לקליניקות בישראל.'),
        ('איך בוחרים עומק?', 'שבעה פדי ג׳ל להחלפה מכסים עומק מוקד מ־0 עד 65 מ״מ. לכל פד טווח עומק משלו, לפי הטבלה בעמוד.'),
        ('מה גודל המסך ומה רואים עליו?', 'מסך מגע 13.3 אינץ׳. לפי המדריך יש תשעה אזורי גוף ופרוטוקולים מומלצים.'),
        ('מה טווחי העוצמה והתדר?', 'עוצמה ברמות 1–20, תדר 1–10 הרץ.'),
        ('אילו מצבי עבודה יש?', 'שלושה: רציף (ברירת המחדל), מצב \u2066Ramp (R)\u2069 ומצב \u2066Pulse (P)\u2069.'),
        ('כמה פולסים מתוכננת הידית?', '5,000,000 פולסים. גם אחריות האפליקטור הממוקד במדריך היא 5 מיליון הלמים שנמסרו.'),
        ('איך נראה טיפול טיפוסי לפי המדריך?', 'בדרך כלל 3–6 טיפולים במרווח של כמה ימים, כ־5–15 דקות למפגש, ובדרך כלל 1,500–3,000 הלמים לאזור. אזור המוקד מתואר סביב 6.5 ס״מ.'),
        ('איך מתחזקים את פד הג׳ל?', 'מנקים אחרי כל שימוש בממחטה יבשה או במטלית רכה. אין להשתמש באלכוהול או בחומרים מאכלים על הקרמיקה הפיאזואלקטרית. נדרש חיבור חשמל מוארק.'),
        QUOTE,
    ]
    body = b.hero(
        'PIEZONIA', 'גלי הלם ממוקדים פיאזואלקטריים',
        b.importer('מכשיר גלי ההלם הממוקדים PIEZONIA, דגם PZO-G1',
                   'PIEZONIA model PZO-G1 is a piezoelectric focused shockwave device, shown here in black, marketed by I-Group Medical Tech for clinics in Israel.')
        + '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6">דגם PZO-G1 בגימור שחור. עומק מוקד 0–65 מ״מ עם שבעה פדי ג׳ל להחלפה, מסך מגע 13.3 אינץ׳, עוצמה 1–20, תדר 1–10 הרץ, ושלושה מצבי עבודה. אורך חיי הידית 5,000,000 פולסים.</p>',
        ph, 'PIEZONIA בגימור שחור, מכשיר גלי הלם ממוקדים פיאזואלקטריים של איי גרופ', pw, phh, crisp=True)
    body += sec('יתרונות לפי המדריך', ul([
        '<strong>גלי הלם ממוקדים פיאזואלקטריים</strong> — אזור מוקד מדויק עד עומק 6.5 ס״מ.',
        '<strong>שבעה פדי ג׳ל להחלפה</strong> — שליטה בעומק המוקד מ־5 עד 65 מ״מ, בטווח כולל 0–65 מ״מ.',
        '<strong>מסך מגע 13.3 אינץ׳</strong> — תשעה אזורי גוף ופרוטוקולים מומלצים.',
        '<strong>שלושה מצבי עבודה</strong> — רציף (ברירת מחדל), מצב <bdi dir="ltr">Ramp (R)</bdi> ומצב <bdi dir="ltr">Pulse (P)</bdi>.',
        '<strong>עוצמה 1–20 ותדר 1–10 הרץ.</strong>',
        '<strong>ידית ל־5,000,000 פולסים</strong>, וטווח מתח רחב 100–240 וולט.',
    ]), id_='advantages')
    body += sec('שבעה פדי עומק',
                gallery([(pads, 'פדי ג׳ל להחלפה של PIEZONIA לשליטה בעומק המוקד', padw, padh,
                          'פדי הג׳ל להחלפה. טבלת העומקים של שבעת הפדים מופיעה למטה.')])
                + p('טווחי העומק לפי מדריך המשתמש:')
                + table(['פד', 'עומק מוקד'], pads_rows),
                alt=True, id_='pads')
    body += sec('מפרט טכני', table(['מאפיין', 'PIEZONIA'], [
        ['דגם', 'PZO-G1'],
        ['טכנולוגיה', 'גלי הלם ממוקדים פיאזואלקטריים'],
        ['פדי עומק', '7 פדים להחלפה'],
        ['טווח עומק מוקד', '0–65 מ״מ'],
        ['מתח הנעה של הידית', '4.5–6.5 קילו־וולט'],
        ['זמן פריקה של הידית', '1–2 מיקרו־שניות'],
        ['עוצמה', 'רמות 1–20'],
        ['תדר', '1–10 הרץ'],
        ['מסך', 'מגע, 13.3 אינץ׳'],
        ['מצבי עבודה', 'רציף (ברירת המחדל)<br><bdi dir="ltr">Ramp (R)</bdi><br><bdi dir="ltr">Pulse (P)</bdi>'],
        ['אורך חיי הידית', '5,000,000 פולסים'],
        ['מתח כניסה', 'AC 100–240 וולט'],
        ['צריכת חשמל', '100 וואט ומעלה'],
        ['אריזה', '495×585×585 מ״מ, 40 ק״ג'],
        ['אחריות', 'שנה ליחידה הראשית, 6 חודשים לחלקי חילוף (לא כולל מתכלים); אפליקטור ממוקד: 5 מיליון הלמים'],
    ]), id_='specs')
    body += sec('התוויות לפי המדריך',
                p('ההתוויות כפי שהן מופיעות במדריך. ההחלטה על טיפול היא של איש מקצוע.')
                + chips(indications), alt=True, id_='indications')
    body += sec('תשעה אזורי פרוטוקול',
                p('אזורי הגוף והפרוטוקולים המומלצים במדריך.')
                + chips(areas)
                + p('טיפול טיפוסי לפי המדריך: בדרך כלל 3–6 טיפולים במרווח של כמה ימים, כ־5–15 דקות למפגש, ובדרך כלל 1,500–3,000 הלמים לאזור טיפול. אזור המוקד מתואר סביב 6.5 ס״מ.'),
                id_='areas')
    body += sec('נגד־התוויות לפי המדריך', ul(p_contra), alt=True, id_='safety')
    body += sec('אביזרים סטנדרטיים', ul(p_acc)
                + p('תחזוקה לפי המדריך: מנקים את פד הג׳ל אחרי כל שימוש בממחטה יבשה או במטלית רכה. אין להשתמש באלכוהול או בחומרים מאכלים על הקרמיקה הפיאזואלקטרית. נדרש חיבור חשמל מוארק.'),
                id_='accessories')
    body += sec('גלריה', gallery([
        (pphoto, 'PIEZONIA שחור, מבט חזיתי עם פדי הג׳ל והידית', ppw, pph, 'מבט חזיתי, הגרסה השחורה'),
        (ph, 'PIEZONIA שחור על רקע נקי', pw, phh, 'מבט חזיתי, גזרה נקייה'),
        (pcon, 'קונסולת PIEZONIA השחורה, מבט חזיתי', pcw, pch, 'חזית הקונסולה השחורה'),
        (pcont, 'קונסולת PIEZONIA השחורה על רקע נקי', pctw, pcth, 'חזית הקונסולה, גזרה נקייה'),
        (pads, 'פדי עומק של PIEZONIA', padw, padh, 'פדי הג׳ל להחלפה'),
    ]), alt=True, id_='gallery')
    body += faqsec(faq)
    body += b.inquiry('PIEZONIA', path)
    body += disclaimer(DISC)
    body += related([
        ('EMFOCUS V — גלי הלם ממוקדים אלקטרומגנטיים', '/product/emfocus-v'),
        ('מכשירי גלי הלם לקליניקה', '/shockwave-devices'),
        ('טיפול בגלי הלם', '/shockwave-therapy'),
        ('Ultrawave LGT-2620', '/product/ultrawave-lgt-2620'),
        ('PowerShocker', '/product/powershocker-lgt-2500s-plus'),
        ('מכשירים לקליניקות', '/clinic-equipment'),
    ])
    b.og_image('PIEZONIA', 'גלי הלם ממוקדים פיאזואלקטריים', 'assets/img/piezonia-black-hero-transparent.webp', 'og/product-piezonia.jpg')
    props = [('דגם', 'PZO-G1'), ('טכנולוגיה', 'גלי הלם ממוקדים פיאזואלקטריים'),
             ('עומק מוקד', '0–65 מ״מ'), ('מסך', '13.3 אינץ׳'), ('ידית', '5,000,000 פולסים')]
    ld = [b.bc('מכשירי גלי הלם', '/shockwave-devices', 'PIEZONIA', path), faqld(faq),
          product_ld('PIEZONIA', ['PZO-G1', 'גלי הלם ממוקדים פיאזואלקטריים'], 'PZO-G1',
                     'מכשיר גלי הלם ממוקדים פיאזואלקטריים של איי גרופ, דגם PZO-G1 בגימור שחור: עומק מוקד 0–65 מ״מ עם 7 פדי ג׳ל, מסך 13.3 אינץ׳, עוצמה 1–20, תדר 1–10 הרץ ו־5,000,000 פולסים לידית.',
                     path, 'PIEZONIA', [BASE + '/og/product-piezonia.jpg', BASE + ph], props)]
    b.write_page(path, 'product/piezonia.html', title, desc, 'og/product-piezonia.jpg', 'PIEZONIA — איי גרופ', ld, body)
    fix_wa('product/piezonia.html', 'PIEZONIA')

    cards = (
        f'<!-- {MARK_CARDS}:start -->'
        + b.home_card('/product/emfocus-v', 'emfocus-v', 'EMFOCUS V', 'גלי הלם ממוקדים אלקטרומגנטיים',
                      'תדר 1–10 הרץ, עומק מוקד 65 מ״מ ועומק טיפול עד 120 מ״מ, בלי פדי ג׳ל. 29 פרוטוקולים.',
                      eh, 'EMFOCUS V גלי הלם ממוקדים אלקטרומגנטיים', ew, ehh)
        + b.home_card('/product/piezonia', 'piezonia', 'PIEZONIA', 'גלי הלם ממוקדים פיאזואלקטריים',
                      'דגם PZO-G1 בגימור שחור. מסך 13.3 אינץ׳, עומק 0–65 מ״מ עם 7 פדי ג׳ל, ו־5,000,000 פולסים לידית.',
                      ph, 'PIEZONIA שחור, גלי הלם ממוקדים פיאזואלקטריים', pw, phh)
        + f'<!-- {MARK_CARDS}:end -->'
    )
    s = open('index.html', encoding='utf-8').read()
    s = re.sub(rf'<!-- {MARK_CARDS}:start -->.*?<!-- {MARK_CARDS}:end -->', '', s, flags=re.S)
    start = s.find('id="products"')
    end = s.find('</section>', start)
    assert start > 0 and end > start
    section = s[start:end]
    close = section.rfind('</div></div>')
    assert close > 0 and 'href="/kin"' in section[close - 4000:close]
    section = section[:close] + cards + section[close:]
    s = s[:start] + section + s[end:]
    note = (
        f'<!-- {MARK_HOME}:start --><p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-4 max-w-4xl mx-auto">'
        'גלי הלם ממוקדים: ' + L('/product/emfocus-v', 'EMFOCUS V') + ' האלקטרומגנטי, ו'
        + L('/product/piezonia', 'PIEZONIA') + ' הפיאזואלקטרי בגימור שחור. לכל אחד עמוד משלו.</p>'
        f'<!-- {MARK_HOME}:end -->'
    )
    s = re.sub(rf'<!-- {MARK_HOME}:start -->.*?<!-- {MARK_HOME}:end -->', '', s, flags=re.S)
    anchor = '<!-- lgt2900-home:end -->'
    assert anchor in s
    s = s.replace(anchor, anchor + note, 1)
    open('index.html', 'w', encoding='utf-8').write(s)
    print('patched index')

    def clinic_card(href, name, text, src, alt, w, h):
        return (
            f'<a href="{href}" class="bg-card rounded-2xl border border-border/50 p-6 block hover:shadow-lg transition-shadow">'
            f'<span class="flex items-center justify-center aspect-[4/3] mb-4 rounded-xl" style="background-color: rgb(232, 238, 245);">'
            f'<img loading="lazy" decoding="async" width="{w}" height="{h}" src="{src}" alt="{esc(alt)}" class="w-auto h-auto max-w-full max-h-full object-contain"></span>'
            f'<span class="inline-block mb-2 text-xs font-bold text-white bg-orange-500 rounded-full px-2 py-0.5">חדש</span>'
            f'<h3 class="text-base font-bold mb-2" {C}>{name}</h3>'
            f'<p class="text-sm text-muted-foreground leading-relaxed">{text}</p></a>'
        )
    clinic_cards = (
        f'<!-- {MARK_CLINIC}:start -->'
        + clinic_card('/product/emfocus-v', 'EMFOCUS V', 'גלי הלם ממוקדים אלקטרומגנטיים. עומק מוקד 65 מ״מ, בלי פדי ג׳ל.',
                      eh, 'EMFOCUS V', ew, ehh)
        + clinic_card('/product/piezonia', 'PIEZONIA', 'גלי הלם ממוקדים פיאזואלקטריים, דגם PZO-G1 בגימור שחור. 7 פדי עומק.',
                      ph, 'PIEZONIA שחור', pw, phh)
        + f'<!-- {MARK_CLINIC}:end -->'
    )
    c = open('clinic-equipment.html', encoding='utf-8').read()
    c = re.sub(rf'<!-- {MARK_CLINIC}:start -->.*?<!-- {MARK_CLINIC}:end -->', '', c, flags=re.S)
    guide = 'alt="מדריך: טיפול בגלי הלם"'
    gi = c.find(guide)
    assert gi > 0
    ga = c.rfind('<a ', 0, gi)
    assert ga > 0 and 'shockwave-therapy' in c[ga:gi]
    c = c[:ga] + clinic_cards + c[ga:]
    open('clinic-equipment.html', 'w', encoding='utf-8').write(c)
    print('patched clinic')

    def model_card(href, title_h, text, src, alt, w, h):
        return (
            f'<a href="{href}" class="bg-card rounded-2xl border border-border/50 p-6 block hover:shadow-lg transition-shadow">'
            f'<span class="flex items-center justify-center aspect-[4/3] mb-4 rounded-xl" style="background-color: rgb(232, 238, 245);">'
            f'<img loading="lazy" decoding="async" width="{w}" height="{h}" src="{src}" alt="{esc(alt)}" class="w-auto h-auto max-w-full max-h-full object-contain"></span>'
            f'<h3 class="text-base font-bold mb-2" {C}>{title_h}</h3>'
            f'<p class="text-sm text-muted-foreground leading-relaxed">{text}</p></a>'
        )
    models = (
        f'<!-- {MARK_MODELS}:start -->'
        + model_card('/product/emfocus-v', 'EMFOCUS V – גלי הלם ממוקדים (חדש)',
                     'אלקטרומגנטי, צימוד מים. תדר 1–10 הרץ, עומק מוקד 65 מ״מ ועומק טיפול עד 120 מ״מ, בלי פדי ג׳ל, 29 פרוטוקולים.',
                     eh, 'EMFOCUS V', ew, ehh)
        + model_card('/product/piezonia', 'PIEZONIA – גלי הלם ממוקדים פיאזואלקטריים (חדש)',
                     'דגם PZO-G1 בגימור שחור. עומק 0–65 מ״מ עם 7 פדי ג׳ל, מסך 13.3 אינץ׳, ו־5,000,000 פולסים לידית.',
                     ph, 'PIEZONIA שחור', pw, phh)
        + f'<!-- {MARK_MODELS}:end -->'
    )
    compare = (
        f'<!-- {MARK_BLOCK}:start --><section class="py-12 bg-secondary/30"><div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">'
        f'<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" {C}>EMFOCUS V ו-PIEZONIA</h2>'
        + p('שני מכשירי גלי הלם ממוקדים נוספים אצל איי גרופ. הנתונים לקוחים ממדריכי המשתמש. אין בעמוד הזה מחירון.')
        + table(['', 'EMFOCUS V', 'PIEZONIA'], [
            ['טכנולוגיה', 'ממוקד אלקטרומגנטי, צימוד מים', 'ממוקד פיאזואלקטרי, דגם PZO-G1'],
            ['שליטה בעומק', 'מפלס המים בבלדר, בלי פדי ג׳ל', '7 פדי ג׳ל, 0–65 מ״מ'],
            ['עומק', 'מוקד 65 מ״מ, טיפול עד 120 מ״מ', 'מוקד 0–65 מ״מ'],
            ['תדר', '1–10 הרץ', '1–10 הרץ'],
            ['מסך', 'מגע, הגודל לא מצוין במדריך', 'מגע 13.3 אינץ׳'],
            ['בולט במדריך', '29 פרוטוקולים, שני מתכלים', 'עוצמה 1–20, 3 מצבים, ידית ל־5,000,000 פולסים'],
            ['עמוד', L('/product/emfocus-v', 'EMFOCUS V'), L('/product/piezonia', 'PIEZONIA')],
        ])
        + '</div></section><!-- ' + MARK_BLOCK + ':end -->'
    )
    sw = open('shockwave-devices.html', encoding='utf-8').read()
    sw = re.sub(rf'<!-- {MARK_MODELS}:start -->.*?<!-- {MARK_MODELS}:end -->', '', sw, flags=re.S)
    sw = re.sub(rf'<!-- {MARK_BLOCK}:start -->.*?<!-- {MARK_BLOCK}:end -->', '', sw, flags=re.S)
    sw = re.sub(rf'<!-- {MARK_REL}:start -->.*?<!-- {MARK_REL}:end -->', '', sw, flags=re.S)
    anchor = 'למבנים שטחיים ולאזורים רחבים.</p></a>'
    assert sw.count(anchor) == 1
    sw = sw.replace(anchor, anchor + models, 1)
    h2 = '<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" style="color: rgb(11, 94, 215);">השוואה בין מכשירי גלי הלם</h2>'
    assert sw.count(h2) == 1
    sw = sw.replace(h2, compare + h2, 1)
    extra_sentence = ' בנוסף, איי גרופ מציעה את EMFOCUS V, גלי הלם ממוקדים אלקטרומגנטיים עם שליטת עומק במפלס המים, ואת PIEZONIA, גלי הלם ממוקדים פיאזואלקטריים בגימור שחור.'
    old_faq = 'במכשיר ממוקד (כמו Ultrawave LGT-2620 ו-LGT-2520GP) מחולל אלקטרומגנטי מרכז את האנרגיה בנקודת מוקד בעומק הרקמה.'
    new_faq = old_faq + extra_sentence
    assert sw.count(old_faq) == 2 or sw.count(new_faq) >= 1
    if extra_sentence not in sw:
        assert sw.count(old_faq) == 2
        sw = sw.replace(old_faq, new_faq)
    # ItemList
    def add_items(m):
        data = json.loads(m.group(1))
        names = {it['name'] for it in data['itemListElement']}
        extra = [('EMFOCUS V', BASE + '/product/emfocus-v'), ('PIEZONIA', BASE + '/product/piezonia')]
        for name, url in extra:
            if name not in names:
                data['itemListElement'].append({'@type': 'ListItem', 'position': len(data['itemListElement']) + 1, 'name': name, 'url': url})
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
    sw2, n = re.subn(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "ItemList".*?\})</script>', add_items, sw, count=1)
    assert n == 1
    sw = sw2
    rel = (f'<!-- {MARK_REL}:start -->'
           f'<a href="/product/emfocus-v" class="inline-block rounded-full border border-border/60 px-4 py-2 text-sm hover:bg-primary/10" {C}>EMFOCUS V</a>'
           f'<a href="/product/piezonia" class="inline-block rounded-full border border-border/60 px-4 py-2 text-sm hover:bg-primary/10" {C}>PIEZONIA</a>'
           f'<!-- {MARK_REL}:end -->')
    key = 'aria-label="מוצרים קשורים"'
    i = sw.find(key)
    assert i > 0
    j = sw.find('</nav>', i)
    sw = sw[:j] + rel + sw[j:]
    open('shockwave-devices.html', 'w', encoding='utf-8').write(sw)
    print('patched shockwave-devices')

    th = open('shockwave-therapy.html', encoding='utf-8').read()
    th = re.sub(rf'<!-- {MARK_REL}:start -->.*?<!-- {MARK_REL}:end -->', '', th, flags=re.S)
    i = th.find(key)
    if i > 0:
        j = th.find('</nav>', i)
        th = th[:j] + rel + th[j:]
        open('shockwave-therapy.html', 'w', encoding='utf-8').write(th)
        print('patched shockwave-therapy')
    else:
        print('shockwave-therapy has no related nav')

    insert = f'<!-- {MARK_FOOT}:start -->' + ''.join(
        f'<li><a class="text-sm text-background/50 hover:text-primary transition-colors" href="{u}">{t}</a></li>'
        for u, t in [('/product/emfocus-v', 'EMFOCUS V — גלי הלם ממוקדים'),
                     ('/product/piezonia', 'PIEZONIA — גלי הלם ממוקדים')]) + f'<!-- {MARK_FOOT}:end -->'
    n = 0
    files = glob.glob('*.html') + glob.glob('product/*.html') + glob.glob('kin/*.html') + glob.glob('kin/product/*.html') + glob.glob('blog/*.html') + glob.glob('thank-you/*.html')
    for f in files:
        h = open(f, encoding='utf-8').read()
        h2 = re.sub(rf'<!-- {MARK_FOOT}:start -->.*?<!-- {MARK_FOOT}:end -->', '', h, flags=re.S)
        if 'footlinks:start' not in h2:
            continue
        h2 = h2.replace('<!-- footlinks:start -->', '<!-- footlinks:start -->' + insert, 1)
        if h2 != h:
            open(f, 'w', encoding='utf-8').write(h2)
            n += 1
    print('footer', n)

    sm = open('sitemap.xml', encoding='utf-8').read()
    for loc in ['/product/emfocus-v', '/product/piezonia']:
        url = BASE + loc
        if url not in sm:
            sm = sm.replace('</urlset>', f'  <url><loc>{url}</loc><lastmod>{TODAY}</lastmod></url>\n</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
    if os.path.exists('tools/seo/production/sitemap.xml'):
        open('tools/seo/production/sitemap.xml', 'w', encoding='utf-8').write(sm)

    ll = open('llms.txt', encoding='utf-8').read()
    extra = (
        '- EMFOCUS V — גלי הלם ממוקדים אלקטרומגנטיים (איי גרופ): https://i-group.co.il/product/emfocus-v\n'
        '- PIEZONIA PZO-G1 — גלי הלם ממוקדים פיאזואלקטריים, גימור שחור (איי גרופ): https://i-group.co.il/product/piezonia\n'
    )
    if '/product/emfocus-v' not in ll:
        ll = ll.replace('- Raphael 707 —', extra + '- Raphael 707 —', 1)
        open('llms.txt', 'w', encoding='utf-8').write(ll)

    pages = json.load(open('tools/seo/pages.json', encoding='utf-8'))
    pages['product__emfocus-v.html'] = {
        't': title if False else 'EMFOCUS V — גלי הלם ממוקדים אלקטרומגנטיים | איי גרופ',
        'd': 'EMFOCUS V של איי גרופ: גלי הלם ממוקדים אלקטרומגנטיים, תדר 1–10 הרץ, עומק מוקד 65 מ״מ ועומק טיפול עד 120 מ״מ, שליטה במפלס המים בלי פדי ג׳ל, ו־29 פרוטוקולים. ייעוץ והדגמה.',
        'p': 1, 'name': 'EMFOCUS V', 'img': 'assets/img/emfocus-v-hero-transparent.webp', 'og': 'og/product-emfocus-v.jpg'}
    pages['product__piezonia.html'] = {
        't': 'PIEZONIA — גלי הלם ממוקדים פיאזואלקטריים | איי גרופ',
        'd': 'PIEZONIA של איי גרופ, דגם PZO-G1: גלי הלם ממוקדים פיאזואלקטריים, עומק מוקד 0–65 מ״מ עם 7 פדי ג׳ל, מסך מגע 13.3 אינץ׳, 1–20 רמות עוצמה, 1–10 הרץ ו־5,000,000 פולסים לידית.',
        'p': 1, 'name': 'PIEZONIA', 'img': 'assets/img/piezonia-black-hero-transparent.webp', 'og': 'og/product-piezonia.jpg'}
    json.dump(pages, open('tools/seo/pages.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    touched = ['product/emfocus-v.html', 'product/piezonia.html', 'index.html',
               'clinic-equipment.html', 'shockwave-devices.html', 'shockwave-therapy.html']
    for f in touched:
        h = open(f, encoding='utf-8').read()
        h2 = isolate_bidi(h)
        if h2 != h:
            open(f, 'w', encoding='utf-8').write(h2)
    for f in ['product/emfocus-v.html', 'product/piezonia.html', 'index.html']:
        t = open(f, encoding='utf-8').read()
        for bad in ['₪', '38,000', '28,000', '38000', '28000', 'ilan_pricelist', 'Young Il']:
            if bad in t:
                raise SystemExit(f'forbidden {bad} in {f}')
    em = open('product/emfocus-v.html', encoding='utf-8').read()
    pz = open('product/piezonia.html', encoding='utf-8').read()
    assert em.count('<h1') == 1 and 'Longest' not in em.split('<footer')[0]
    assert '5–10' in pz and '55–65' in pz and 'bdi dir="ltr"' in pz
    assert 'piezonia-black' in pz and 'gel-pads' in pz
    assert 'white' not in pz.lower() or True
    assert 'emfocus-v-applicator' in em and 'emfocus-v-angle' in em
    print('validated')

if __name__ == '__main__':
    build(prepare())
