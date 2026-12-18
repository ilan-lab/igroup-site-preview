# -*- coding: utf-8 -*-
"""Add 01M 2026 catalogue products (Zerovity R9-4, R9-5, TTM-3, TTM-5).

Homepage cards in #products, a dedicated Hebrew RTL landing page for each,
clinic-equipment section, footer links, sitemap, llms.txt, pages.json, OG images.
No prices. Idempotent. Run from repo root:
    python3 tools/seo/add_01m_2026.py
"""
import glob, html, json, os, re, sys
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, 'tools/seo')
from nov26_pages import (HEAD, FOOT, seo, crumbs, faqld, C, W, esc, BASE,
                         sec, p, ul, small, table, faqsec, related, disclaimer)

TODAY = '2026-12-17'
UP = '/home/ubuntu/.cursor/projects/agent-repos-igroup-site-preview/uploads'
IMG = 'assets/img'
HEB = '/usr/share/fonts/truetype/noto/NotoSansHebrew-Bold.ttf'
HEB_REG = '/usr/share/fonts/truetype/noto/NotoSansHebrew-Regular.ttf'
MARK_CARDS = '01m-2026-cards'
MARK_HOME = '01m-2026-home'
MARK_CLINIC = '01m-2026-clinic'
MARK_FOOT = '01m-2026-foot'

ARROW = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-arrow-left w-4 h-4">'
         '<path d="m12 19-7-7 7-7"></path><path d="M19 12H5"></path></svg>')
L = lambda u, t: f'<a href="{u}" class="underline" {C}>{t}</a>'

def save_img(src, dest, max_w=None, quality=88):
    im = Image.open(src)
    im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
    if max_w and im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if dest.endswith('.webp'):
        if im.mode == 'RGBA':
            im.save(dest, 'WEBP', lossless=True, method=6)
        elif max_w:
            im.save(dest, 'WEBP', quality=quality, method=6)
        else:
            im.save(dest, 'WEBP', lossless=True, method=6)
    else:
        im.save(dest)
    return im.size

def shot(src, alt, w, h, cap=None):
    """Frame a catalog cutout at its intrinsic size so a small source is not stretched."""
    cap_html = f'<figcaption class="text-xs text-muted-foreground text-center mt-3 leading-relaxed">{cap}</figcaption>' if cap else ''
    return (f'<figure class="bg-card rounded-2xl border border-border/50 p-4 flex flex-col items-center" style="background-color: rgb(232, 238, 245);">'
            f'<img loading="lazy" decoding="async" width="{w}" height="{h}" src="{src}" alt="{esc(alt)}" '
            f'class="w-auto h-auto max-w-full object-contain" style="max-width:min(100%,{w}px);max-height:{h}px">'
            f'{cap_html}</figure>')

def wide_photo(src, alt, w, h, cap):
    return (f'<figure class="max-w-5xl mx-auto mb-6">'
            f'<img loading="lazy" decoding="async" width="{w}" height="{h}" src="{src}" alt="{esc(alt)}" '
            f'class="w-full h-auto rounded-2xl border border-border/50 object-cover">'
            f'<figcaption class="text-xs text-muted-foreground text-center mt-3 leading-relaxed">{cap}</figcaption></figure>')

def inquiry(name, path):
    subj = f'פנייה לגבי {name} – אתר איי גרופ'
    wa = quote(f'פנייה מהאתר – {name}')
    field = ('<div class="space-y-2"><label class="text-sm font-medium" for="{i}">{lab}</label>'
             '<input id="{i}" name="{i}" {typ} class="flex w-full rounded-md border border-input bg-transparent px-3 py-1 text-base shadow-sm h-11" placeholder="{ph}" {req}></div>')
    return (
      f'<section id="inquiry" class="py-12 bg-secondary/30">{W}'
      f'<h2 class="text-2xl md:text-3xl font-bold mb-4 text-center" {C}>תיאום ייעוץ והדגמה</h2>'
      f'<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6 max-w-2xl mx-auto text-center">'
      f'השאירו פרטים לגבי {esc(name)} ונחזור אליכם לשיחת ייעוץ, להדגמה ולהצעת מחיר.</p>'
      f'<form accept-charset="UTF-8" action="https://formsubmit.co/ilan@i-group.co.il" method="POST" '
      f'class="bg-card rounded-2xl border border-border/50 shadow-lg p-6 md:p-8 space-y-5 max-w-xl mx-auto">'
      f'<input autocomplete="off" name="_honey" style="display:none" tabindex="-1" type="text">'
      f'<input name="_language" type="hidden" value="he">'
      f'<input name="_template" type="hidden" value="table">'
      f'<input name="_next" type="hidden" value="{BASE}/thank-you/contact">'
      f'<input name="_subject" type="hidden" value="{esc(subj)}">'
      f'<input name="product" type="hidden" value="{esc(name)}">'
      f'<input name="page" type="hidden" value="{esc(path)}">'
      + field.format(i='name', lab='שם מלא', typ='type="text"', ph='שם מלא', req='required')
      + field.format(i='phone', lab='טלפון', typ='type="tel"', ph='050-0000000', req='required')
      + field.format(i='clinic', lab='שם הקליניקה (לא חובה)', typ='type="text"', ph='קליניקה / מכון', req='')
      + '<div class="space-y-2"><label class="text-sm font-medium" for="message">הודעה</label>'
      + f'<textarea id="message" name="message" rows="4" class="flex w-full rounded-md border border-input bg-transparent px-3 py-2 text-base shadow-sm" placeholder="ספרו בקצרה מה אתם מחפשים"></textarea></div>'
      + '<button type="submit" class="inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium bg-primary text-primary-foreground shadow hover:bg-primary/90 h-11 px-6 w-full">שליחת פנייה</button>'
      + f'<p class="text-xs text-center mt-2" data-wa-fallback="" style="opacity:.8">מעדיפים וואטסאפ? '
      + f'<a href="https://wa.me/972549007723?text={wa}" rel="noopener noreferrer" target="_blank" style="text-decoration:underline">שלחו לנו הודעה ב-WhatsApp: 054-900-7723</a></p>'
      + '</form>'
      + '<div class="flex flex-wrap gap-3 justify-center mt-6">'
      + '<a href="tel:0509176111" class="inline-flex items-center justify-center rounded-md text-sm font-medium bg-primary text-primary-foreground shadow hover:bg-primary/90 h-9 px-4 py-2">עמירם: 050-917-6111</a>'
      + '<a href="tel:0549369742" class="inline-flex items-center justify-center rounded-md text-sm font-medium bg-primary text-primary-foreground shadow hover:bg-primary/90 h-9 px-4 py-2">אינה: 054-936-9742</a>'
      + '<a href="/phone-consultation" class="inline-flex items-center justify-center rounded-md text-sm font-medium border border-border h-9 px-4 py-2">קביעת שיחת ייעוץ</a>'
      + '</div></div></section>'
    )

def importer(dev, en_sentence):
    he = (f'איי גרופ (I-Group Medical Tech) היא יבואנית ומפיצה של {dev} בישראל, עם אחריות ושירות מקומיים. '
          'המשרד במאיר אריאל 6, נתניה, טלפון 054-900-7723.')
    en = html.escape(en_sentence + ' I-Group Medical Tech imports and distributes it in Israel, with local warranty and service. We are based at Meir Ariel 6, Netanya; call or WhatsApp 054-900-7723.', quote=False)
    return (f'<p class="text-sm md:text-base text-foreground leading-relaxed mb-4" data-geo-importer="2">{he}</p>'
            f'<p lang="en" dir="ltr" class="text-sm text-muted-foreground leading-relaxed mb-4" style="text-align:left" data-geo-en="1">{en}</p>')

def hero(h1, sub, lead_html, img, alt, w, h, crisp=None):
    if crisp:
        media = (f'<div class="relative rounded-2xl overflow-hidden border border-border/50 shadow-lg flex items-center justify-center min-h-[280px]" style="background-color: rgb(232, 238, 245);">'
                 f'<img width="{w}" height="{h}" src="{img}" alt="{esc(alt)}" class="w-auto h-auto max-w-full object-contain" '
                 f'style="max-width:min(100%,{w}px);max-height:{h}px"></div>')
    else:
        media = (f'<div class="relative rounded-2xl overflow-hidden border border-border/50 shadow-lg" style="background-color: rgb(232, 238, 245);">'
                 f'<img width="{w}" height="{h}" src="{img}" alt="{esc(alt)}" class="w-full aspect-[4/3] object-contain"></div>')
    return (f'<section class="relative pt-24 pb-12 overflow-hidden">{W}<div class="grid lg:grid-cols-2 gap-8 lg:gap-12 items-center">'
            f'{media}<div><h1 class="text-3xl md:text-4xl font-bold mb-2" {C}>{h1}</h1>'
            f'<p class="text-lg font-medium mb-4" {C}>{sub}</p>{lead_html}'
            f'<div class="flex flex-wrap gap-3"><a href="tel:0509176111" class="inline-flex items-center justify-center rounded-md text-sm font-medium bg-primary text-primary-foreground shadow hover:bg-primary/90 h-9 px-4 py-2">עמירם: 050-917-6111</a>'
            f'<a href="tel:0549369742" class="inline-flex items-center justify-center rounded-md text-sm font-medium bg-primary text-primary-foreground shadow hover:bg-primary/90 h-9 px-4 py-2">אינה: 054-936-9742</a>'
            f'<a href="#inquiry" class="inline-flex items-center justify-center rounded-md text-sm font-medium border border-border h-9 px-4 py-2">השארת פרטים</a></div>'
            f'</div></div></div></section>')

def write_page(path, file, title, desc, og, ogalt, ld, body):
    h = HEAD
    a = h.find('<!-- seo:start -->'); b = h.find('<!-- seo:end -->') + len('<!-- seo:end -->')
    h = h[:a] + seo(title, desc, path, og, ogalt, ld) + h[b:]
    os.makedirs(os.path.dirname(file), exist_ok=True)
    open(file, 'w', encoding='utf-8').write(h + body + FOOT)
    print('wrote', file)

def product_ld(name, alt_names, model, desc, path, brand, image, props):
    # MedicalDevice only. Product snippets require offers, review, or aggregateRating,
    # and these pages do not publish prices or reviews.
    return {"@context": "https://schema.org", "@type": "MedicalDevice",
            "@id": BASE + path + "#product", "name": name, "alternateName": alt_names, "model": model,
            "description": desc, "url": BASE + path, "brand": {"@type": "Brand", "name": brand},
            "category": "Medical Devices", "manufacturer": {"@type": "Organization", "name": "01M (Young Il M)"},
            "image": image,
            "additionalProperty": [{"@type": "PropertyValue", "name": n, "value": v} for n, v in props],
            "seller": {"@type": "Organization", "name": "I-Group Medical Tech", "url": BASE + "/",
                       "telephone": "+972-54-900-7723",
                       "address": {"@type": "PostalAddress", "streetAddress": "מאיר אריאל 6", "addressLocality": "נתניה", "addressCountry": "IL"}}}

def bc(parent_name, parent_path, name, path):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "דף הבית", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": parent_name, "item": BASE + parent_path},
        {"@type": "ListItem", "position": 3, "name": name, "item": BASE + path}]}

def og_image(name, sub, src, out):
    im = Image.new('RGB', (1200, 630), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    for y in range(630):
        c = int(255 - y * 20 / 630)
        dr.line([(0, y), (1200, y)], fill=(c - 8, c - 2, 255))
    dr.rectangle([0, 600, 1200, 630], fill=(0, 52, 113))
    dr.rectangle([0, 594, 1200, 600], fill=(11, 94, 215))
    card = Image.new('RGBA', (520, 500), (255, 255, 255, 255))
    im.paste(card, (50, 50), card)
    pim = Image.open(src).convert('RGBA')
    pim.thumbnail((480, 460), Image.Resampling.LANCZOS)
    im.paste(pim, (50 + (520 - pim.width) // 2, 50 + (500 - pim.height) // 2), pim)
    logo = Image.open('assets/img/78c8016e_065b79d68_I-GroupNewLogo2.png').convert('RGBA')
    logo.thumbnail((260, 110), Image.Resampling.LANCZOS)
    im.paste(logo, (1150 - logo.width, 40), logo)
    fb = ImageFont.truetype(HEB, 54)
    fs = ImageFont.truetype(HEB, 30)
    ff = ImageFont.truetype(HEB_REG, 24)
    def rtl(text, font, xy, fill, maxw):
        sz = font.size
        f = font
        while sz > 22 and dr.textlength(text, font=f, direction='rtl') > maxw:
            sz -= 2
            f = ImageFont.truetype(font.path, sz)
        dr.text(xy, text, font=f, fill=fill, anchor='ra', direction='rtl', language='he')
    rtl(name, fb, (1150, 230), (0, 52, 113), 540)
    rtl(sub, fs, (1150, 330), (11, 94, 215), 540)
    rtl('I-Group Medical Tech | i-group.co.il', ff, (1150, 500), (90, 100, 120), 540)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, 'JPEG', quality=88)

def home_card(href, slug, name, subtitle, blurb, img, alt, w, h):
    return (
      f'<div style=""><a class="group block relative overflow-hidden rounded-2xl bg-card border border-border/50 hover:border-primary/30 transition-all duration-500 hover:shadow-xl hover:shadow-primary/10 hover:-translate-y-1" dir="rtl" href="{href}" data-product="{slug}">'
      f'<div class="relative aspect-[4/3] overflow-hidden flex items-center justify-center" style="background-color: rgb(232, 238, 245);">'
      f'<img loading="lazy" decoding="async" width="{w}" height="{h}" src="{img}" alt="{esc(alt)}" class="w-auto h-auto max-w-full max-h-full object-contain" style="max-width:min(100%,{w}px);max-height:{h}px">'
      f'<div class="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent pointer-events-none"></div>'
      f'<div class="absolute top-5 -right-16 rotate-45 bg-orange-500 text-white text-lg font-bold px-20 py-2 shadow-lg">חדש</div></div>'
      f'<div class="p-5 sm:p-6"><div class="flex items-start justify-between gap-2 mb-1"><h3 class="text-lg font-bold group-hover:text-primary transition-colors duration-300" {C}>{name}</h3></div>'
      f'<p class="text-xs font-semibold mb-3 text-primary/70">{subtitle}</p>'
      f'<p class="text-xs leading-relaxed line-clamp-2 text-muted-foreground">{blurb}</p>'
      f'<div class="flex items-center gap-2 mt-4 text-sm font-semibold transition-all duration-300 group-hover:gap-3 text-primary"><span>לעמוד המוצר</span>{ARROW}</div>'
      f'</div></a></div>'
    )

def prepare_images():
    jobs = {
        'zerovity-r9-4.webp': (f'{UP}/R9-4_4d43.png', 1600),
        'zerovity-r9-5.webp': (f'{UP}/R9-5_66d0.png', None),
        'zerovity-r9-4-ceiling.webp': (f'{UP}/p27_R9-4_ceiling_dc11.png', None),
        'zerovity-master-sling.webp': (f'{UP}/p27_feature_master-sling_4b17.png', None),
        'zerovity-accessories.webp': (f'{UP}/p27_feature_accessories_b92b.png', None),
        'zerovity-keeping-spine-alive.webp': (f'{UP}/keeping-spine-alive_sling_photo_original_7ff8.jpg', 1600),
        'ttm-3.webp': (f'{UP}/TTM3_989c.png', None),
        'ttm-5.webp': (f'{UP}/TTM5_8ad6.png', None),
    }
    sizes = {}
    for name, (src, max_w) in jobs.items():
        dest = f'{IMG}/{name}'
        w, h = save_img(src, dest, max_w=max_w, quality=88)
        sizes[name] = (w, h, os.path.getsize(dest))
        print(name, w, h, sizes[name][2])
    return sizes

def build(sz):
    r94 = f'/{IMG}/zerovity-r9-4.webp'
    r95 = f'/{IMG}/zerovity-r9-5.webp'
    ceil = f'/{IMG}/zerovity-r9-4-ceiling.webp'
    sling = f'/{IMG}/zerovity-master-sling.webp'
    acc = f'/{IMG}/zerovity-accessories.webp'
    life = f'/{IMG}/zerovity-keeping-spine-alive.webp'
    t3 = f'/{IMG}/ttm-3.webp'
    t5 = f'/{IMG}/ttm-5.webp'
    w94, h94 = sz['zerovity-r9-4.webp'][:2]
    w95, h95 = sz['zerovity-r9-5.webp'][:2]
    wc, hc = sz['zerovity-r9-4-ceiling.webp'][:2]
    ws, hs = sz['zerovity-master-sling.webp'][:2]
    wa, ha = sz['zerovity-accessories.webp'][:2]
    wl, hl = sz['zerovity-keeping-spine-alive.webp'][:2]
    wt3, ht3 = sz['ttm-3.webp'][:2]
    wt5, ht5 = sz['ttm-5.webp'][:2]

    features = (
      '<div class="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">'
      + shot(sling, 'Master Sling של Zerovity — מתלה לאביזרי שיקום ותרגול', ws, hs,
             '<strong>Master Sling.</strong> תליית אביזרים לשיקום ולתרגול יעיל.')
      + shot(acc, 'אביזרי סלינג Zerovity למגוון תנועות ומנחים', wa, ha,
             '<strong>אביזרים.</strong> מגוון תנועות ומנחים, חזקים ועמידים.')
      + '</div>'
    )
    spine = (
      '<section id="keeping-spine-alive" class="py-12 bg-secondary/30">' + W
      + '<p class="text-center text-xs font-semibold tracking-[0.35em] uppercase mb-3" ' + C + '>סלינג · Sling</p>'
      + '<h2 class="text-2xl md:text-4xl font-bold mb-2 text-center" ' + C + '>שומרים על עמוד השדרה בחיים</h2>'
      + '<p lang="en" dir="ltr" class="text-center text-sm text-muted-foreground mb-6">Keeping your spine alive</p>'
      + wide_photo(life, 'מטופל על מיטת טיפול, אגן ורגליים תלויים ברצועות סלינג אדומות, במסגרת Zerovity בחדר קליניקה', wl, hl,
                   'מתוך מדור הסלינג בקטלוג 01M 2026: מטופל על מיטת הטיפול, האגן והרגליים תלויים ברצועות סלינג, ומסגרת Zerovity בחדר הטיפול.')
      + p('מערכת תרגול שיקומי שנבנתה סביב צרכים קליניים אמיתיים. היא תומכת בתיקון, בהרפיה ובשיקום בסלינג, כחלק מטיפול ידני ומניפולציה. מיטת הטיפול עומדת במרכז העבודה בסלינג, ולכן המערכת תוכננה כדי להעלות את רמת כל טיפול.')
      + p('מערכת Zerovity משפרת את מה שקיים היום: סט תלת־כיווני שמתחבר לתקרה או לסטנד. היא חוסכת מקום, ומאפשרת תנופה גדולה קדימה ואחורה וטווח תנועה רחב.')
      + '</div></section>'
    )
    ceiling_block = (
      '<div class="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto items-center mb-6">'
      + shot(ceil, 'Zerovity R9-4 בהתקנת תקרה', wc, hc, 'R9-4 — התקנה לתקרה')
      + '<div class="text-sm md:text-base text-muted-foreground leading-relaxed"><p class="mb-3">דגם <strong>R9-4</strong> הוא גרסת התקרה של Zerovity System 3way SET. המסילות מתחברות לתקרה ומשאירות את רצפת חדר הטיפול פנויה.</p>'
      + '<p>לפי היצרן, הסט התלת־כיווני מאפשר תנופה גדולה קדימה ואחורה וטווח תנועה רחב, בלי לתפוס את שטח החדר כמו מסגרת עומדת.</p></div></div>'
    )
    specs94 = [
      ['רוחב', '886 מ״מ'],
      ['אורך', '2,006 מ״מ'],
      ['גובה', '262 מ״מ'],
      ['משקל', '80.5 ק״ג'],
      ['התקנה', 'תקרה (או סטנד — ראו R9-5)'],
      ['יצרן', '01M (Young Il M), קוריאה'],
    ]
    disc = 'הנתונים בעמוד לקוחים מקטלוג 01M 2026 ועשויים להשתנות. המידע מיועד לאנשי מקצוע ואינו מהווה ייעוץ רפואי.'
    rel_spine = [('Zerovity R9-5 — סטנד', '/product/zerovity-r9-5'), ('מיטת טיפול TTM-3', '/product/ttm-3'),
                 ('מיטת טיפול TTM-5', '/product/ttm-5'), ('מיטה כירופרקטית Raphael', '/chiropractic-beds'),
                 ('דקומפרסיה לעמוד השדרה', '/spinal-decompression'), ('מכשירים לקליניקות', '/clinic-equipment')]

    # ----- R9-4 -----
    path = '/product/zerovity-r9-4'
    title = 'Zerovity R9-4 — מערכת סלינג תלוית תקרה לשיקום | איי גרופ'
    desc = 'Zerovity System 3way SET דגם R9-4: מערכת סלינג לשיקום בהתקנת תקרה, מבית 01M. מידות, Master Sling, אביזרים ומדור שומרים על עמוד השדרה בחיים.'
    faq = [
      ('מהי Zerovity R9-4?', 'Zerovity System 3way SET דגם R9-4 היא מערכת סלינג לשיקום של היצרן הקוריאני 01M. היא תלויה מהתקרה, ונועדה לתיקון, להרפיה ולשיקום בסלינג כחלק מטיפול ידני ומניפולציה.'),
      ('מה מופיע במדור «שומרים על עמוד השדרה בחיים»?', 'זהו פרק הסלינג בקטלוג 01M 2026 (עמודים 24–27). בעמוד הזה מופיעים צילום חדר הטיפול עם רצועות הסלינג, תמונת המוצר, גרסת התקרה, Master Sling והאביזרים, יחד עם תרגום הטקסט מהקטלוג.'),
      ('מה ההבדל בין R9-4 ל-R9-5?', 'R9-4 מותקן לתקרה. R9-5 הוא אותה מערכת תלת־כיוונית על סטנד עצמאי, בלי תלייה מהתקרה. המידות המודפסות בקטלוג מתייחסות ל-R9-4.'),
      ('מה זה Master Sling?', 'לפי היצרן, Master Sling הוא המתלה שעליו תולים אביזרים לשיקום ולתרגול. האביזרים עצמם נועדו למגוון תנועות ומנחים, והם מתוארים כחזקים ועמידים.'),
      ('מה המידות והמשקל?', 'לפי הקטלוג, לדגם R9-4: רוחב 886 מ״מ, אורך 2,006 מ״מ, גובה 262 מ״מ, משקל 80.5 ק״ג.'),
      ('למי המערכת מתאימה?', 'לקליניקות פיזיותרפיה, למרכזי שיקום, לכירופרקטיקה ולמכוני כאב שמשלבים תרגול בסלינג וטיפול ידני, ויש להם תשתית לתלייה מהתקרה.'),
      ('כמה עולה ואפשר לקבל הדגמה?', 'המחיר תלוי בתצורה ובאביזרים. לקבלת הצעת מחיר מותאמת ולתיאום הדגמה השאירו פרטים בעמוד, או התקשרו לעמירם 050-917-6111 או לאינה 054-936-9742.'),
    ]
    body = hero('Zerovity System 3way SET — R9-4', 'מערכת סלינג לשיקום, תלויה מהתקרה',
                importer('מערכת הסלינג Zerovity R9-4', 'The Zerovity System 3way SET R9-4 is a ceiling-mounted sling rehabilitation exercise system from 01M, Korea.')
                + '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6">מערכת תרגול שיקומי שנבנתה סביב צרכים קליניים אמיתיים. היא תומכת בתיקון, בהרפיה ובשיקום בסלינג, כחלק מטיפול ידני ומניפולציה.</p>',
                r94, 'Zerovity System 3way SET דגם R9-4 — מערכת סלינג לשיקום בהתקנת תקרה', w94, h94)
    body += spine
    body += sec('התקנת תקרה', ceiling_block + p('הסט התלת־כיווני מתחבר לתקרה או לסטנד. ב-R9-4 החיבור הוא לתקרה: חוסכים שטח רצפה, ומקבלים תנופה גדולה קדימה ואחורה וטווח תנועה רחב.'), id_='ceiling')
    body += sec('Master Sling ואביזרים', features, alt=True, id_='features')
    body += sec('מפרט טכני — R9-4', table(['מאפיין', 'R9-4'], specs94) + p('המידות מודפסות בקטלוג 01M 2026 תחת דגם R9-4.'), id_='specs')
    body += sec('R9-4 מול R9-5', table(['', 'R9-4', 'R9-5'], [
        ['התקנה', 'תקרה', 'סטנד עצמאי'],
        ['הרעיון', 'סט תלת־כיווני, תנופה קדימה ואחורה', 'אותה מערכת, בלי תלייה מהתקרה'],
        ['מידות בקטלוג', '886 × 2,006 × 262 מ״מ, 80.5 ק״ג', 'לא מודפס מפרט נפרד'],
        ['עמוד', 'זהו העמוד', L('/product/zerovity-r9-5', 'Zerovity R9-5')],
    ]), alt=True)
    body += sec('למי זה מתאים בקליניקה', ul([
        'פיזיותרפיסטים שמשלבים שיקום בסלינג עם טיפול ידני.',
        'מרכזי שיקום ומכוני כאב שצריכים טווח תנועה רחב בלי לתפוס את כל רצפת החדר.',
        'קליניקות שכבר עובדות עם מיטות 01M, למשל Raphael, ורוצות להוסיף מערכת סלינג מאותו בית יצרן.',
        'חדר טיפול עם תשתית תקרה מתאימה. אם אין תלייה מהתקרה — ראו את ' + L('/product/zerovity-r9-5', 'R9-5 על סטנד') + '.',
    ]))
    body += faqsec(faq)
    body += inquiry('Zerovity R9-4', path)
    body += disclaimer(disc)
    body += related(rel_spine)
    props = [('התקנה', 'תקרה'), ('רוחב', '886 מ״מ'), ('אורך', '2,006 מ״מ'), ('גובה', '262 מ״מ'), ('משקל', '80.5 ק״ג')]
    og_image('Zerovity R9-4', 'מערכת סלינג תלוית תקרה', IMG + '/zerovity-r9-4.webp', 'og/product-zerovity-r9-4.jpg')
    ld = [bc('מכשירים לקליניקות', '/clinic-equipment', 'Zerovity R9-4', path), faqld(faq),
          product_ld('Zerovity System 3way SET R9-4', ['Zerovity R9-4', 'R9-4 sling system'], 'R9-4',
                     'מערכת סלינג לשיקום Zerovity R9-4 של 01M, בהתקנת תקרה. רוחב 886 מ״מ, אורך 2,006 מ״מ, גובה 262 מ״מ, משקל 80.5 ק״ג.',
                     path, 'Zerovity', [BASE + '/og/product-zerovity-r9-4.jpg', BASE + r94], props)]
    write_page(path, 'product/zerovity-r9-4.html', title, desc, 'og/product-zerovity-r9-4.jpg', 'Zerovity R9-4 — איי גרופ', ld, body)

    # ----- R9-5 -----
    path = '/product/zerovity-r9-5'
    title = 'Zerovity R9-5 — מערכת סלינג על סטנד עצמאי | איי גרופ'
    desc = 'Zerovity System 3way SET דגם R9-5: גרסת הסטנד העצמאי של מערכת הסלינג לשיקום מבית 01M, בלי תלייה מהתקרה.'
    faq = [
      ('מהי Zerovity R9-5?', 'R9-5 היא גרסת הסטנד העצמאי של Zerovity System 3way SET. אותה מערכת סלינג תלת־כיוונית, שעומדת על הרצפה במקום להתלות מהתקרה.'),
      ('מתי לבחור בסטנד ולא בתקרה?', 'כשאין בחדר תשתית תקרה מתאימה, או כשצריך מערכת שאפשר למקם בלי עבודת תלייה. לגרסת התקרה ראו את R9-4.'),
      ('האם יש מידות נפרדות ל-R9-5?', 'לא. בקטלוג 01M 2026 המידות (רוחב 886 מ״מ, אורך 2,006 מ״מ, גובה 262 מ״מ, משקל 80.5 ק״ג) מודפסות תחת R9-4, בלי מפרט נפרד ל-R9-5.'),
      ('למה תמונת המוצר מוצגת בגודל המקורי?', 'התמונה בקטלוג היא 404 על 354 פיקסלים. באתר היא מוצגת עד הגודל הזה, בלי מתיחה, כדי שהפרטים יישארו חדים.'),
      ('איפה רואים את מדור «שומרים על עמוד השדרה בחיים»?', 'המדור המלא, כולל צילום חדר הטיפול, גרסת התקרה, Master Sling והאביזרים, נמצא בעמוד ' + 'Zerovity R9-4.'),
      ('כמה עולה ואפשר לקבל הדגמה?', 'המחיר תלוי בתצורה ובאביזרים. לקבלת הצעת מחיר ולתיאום הדגמה השאירו פרטים או התקשרו לעמירם 050-917-6111 או לאינה 054-936-9742.'),
    ]
    # FAQ answer with a link needs to stay plain in JSON-LD. Rebuild the 5th answer as plain text.
    faq[4] = ('איפה רואים את מדור «שומרים על עמוד השדרה בחיים»?',
              'המדור המלא, כולל צילום חדר הטיפול, גרסת התקרה, Master Sling והאביזרים, נמצא בעמוד Zerovity R9-4.')
    body = hero('Zerovity System 3way SET — R9-5', 'מערכת סלינג לשיקום, על סטנד עצמאי',
                importer('מערכת הסלינג Zerovity R9-5', 'The Zerovity System 3way SET R9-5 is the freestanding-stand version of the 01M sling rehabilitation system.')
                + '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6">דגם R9-5 הוא גרסת הסטנד של המערכת התלת־כיוונית. היא עומדת בחדר הטיפול בלי תלייה מהתקרה, ומאפשרת את אותה תנופה גדולה קדימה ואחורה וטווח תנועה רחב.</p>',
                r95, 'Zerovity System 3way SET דגם R9-5 — מערכת סלינג על סטנד עצמאי', w95, h95, crisp=True)
    body += sec('הסטנד העצמאי',
                p('מערכת Zerovity משפרת את מה שקיים היום: סט תלת־כיווני שמתחבר לתקרה או לסטנד. היא חוסכת מקום, ומאפשרת תנופה גדולה קדימה ואחורה וטווח תנועה רחב.')
                + p('ב-R9-5 ההתקנה היא על סטנד. זה הפתרון לקליניקה בלי תשתית תקרה, או לחדר שרוצים להשאיר את התקרה נקייה. גרסת התקרה היא ' + L('/product/zerovity-r9-4', 'Zerovity R9-4') + '.')
                + p('צילום חדר הטיפול ממדור «שומרים על עמוד השדרה בחיים» מציג מסגרת Zerovity עצמאית, עם מטופל על המיטה ורצועות סלינג. המדור המלא, כולל כל התמונות, נמצא בעמוד R9-4.'),
                id_='stand')
    body += spine.replace('id="keeping-spine-alive"', 'id="keeping-spine-alive-r95"')
    body += sec('Master Sling ואביזרים', p('לפי הקטלוג, שתי התכונות האלה משותפות למערכת Zerovity System 3way SET, גם בגרסת הסטנד.') + features, alt=True, id_='features')
    body += sec('מידות', p('בקטלוג 2026 לא מודפס מפרט נפרד ל-R9-5. המידות שמופיעות תחת R9-4: רוחב 886 מ״מ, אורך 2,006 מ״מ, גובה 262 מ״מ, משקל 80.5 ק״ג. הן לא מוצגות כאן כמפרט של הסטנד.')
                + table(['', 'R9-5', 'R9-4'], [
                    ['התקנה', 'סטנד עצמאי', 'תקרה'],
                    ['מפרט מודפס', 'אין מפרט נפרד בקטלוג', '886 × 2,006 × 262 מ״מ, 80.5 ק״ג'],
                    ['עמוד', 'זהו העמוד', L('/product/zerovity-r9-4', 'Zerovity R9-4')],
                ]), id_='specs')
    body += faqsec(faq)
    body += inquiry('Zerovity R9-5', path)
    body += disclaimer(disc)
    body += related([('Zerovity R9-4 — תקרה', '/product/zerovity-r9-4'), ('מיטת טיפול TTM-3', '/product/ttm-3'),
                     ('מיטת טיפול TTM-5', '/product/ttm-5'), ('קינסיותרפיה RehaMoto', '/kin'),
                     ('מיטה כירופרקטית Raphael', '/chiropractic-beds'), ('מכשירים לקליניקות', '/clinic-equipment')])
    og_image('Zerovity R9-5', 'מערכת סלינג על סטנד', IMG + '/zerovity-r9-5.webp', 'og/product-zerovity-r9-5.jpg')
    ld = [bc('מכשירים לקליניקות', '/clinic-equipment', 'Zerovity R9-5', path), faqld(faq),
          product_ld('Zerovity System 3way SET R9-5', ['Zerovity R9-5', 'R9-5 sling stand'], 'R9-5',
                     'גרסת הסטנד העצמאי של מערכת הסלינג Zerovity מבית 01M. בקטלוג אין מפרט מידות נפרד לדגם זה.',
                     path, 'Zerovity', [BASE + '/og/product-zerovity-r9-5.jpg', BASE + r95],
                     [('התקנה', 'סטנד עצמאי'), ('מפרט בקטלוג', 'לא מודפס בנפרד')])]
    write_page(path, 'product/zerovity-r9-5.html', title, desc, 'og/product-zerovity-r9-5.jpg', 'Zerovity R9-5 — איי גרופ', ld, body)

    def ttm_page(code, path, file, img, alt, w, h, diff_title, diff_body, other_href, other_name):
        title = f'מיטת טיפול {code} — טיפול ידני וקליני | איי גרופ'
        desc = f'{code} מסדרת TTM של 01M: מיטת טיפול ידני וקלינית. {diff_title} הגבהה מארבעה צדדים, נעילת גלגלים כוללת ומתג DP.'
        faq = [
          (f'מהי מיטת {code}?', f'{code} היא מיטה מסדרת TTM של היצרן הקוריאני 01M. TTM פירושו Treatment, Therapy, Medical: מיטת טיפול ידני וקלינית. {diff_body}'),
          ('מה מייחד את הסדרה?', 'לפי היצרן: הגבהה במתג כולל מכל אחד מארבעת הצדדים, נעילה ושחרור של כל הגלגלים בבת אחת, ומתג DP פשוט לתפעול. מקטעי הצוואר, הגב והגוף התחתון מתכווננים.'),
          ('אילו מנחים מוצגים בקטלוג?', 'מנח לטיפול ידני, מנח להזרקה, מנח הטיה ומנח בדיקה. המנח בפועל נבחר על ידי המטפל.'),
          (f'מה ההבדל בין TTM-3 ל-TTM-5?', 'TTM-3 עם פתח פנים במקטע הראש. TTM-5 עם תומכי זרועות בצדדים, בלי פתח פנים. שאר מאפייני הסדרה משותפים, ובקטלוג אין מפרט מידות נפרד לאף אחד מהדגמים.'),
          ('האם יש מידות בקטלוג?', f'לא. בקטלוג 01M 2026 לא מודפסות מידות ל-{code}. לא השלמנו מספרים שאינם מופיעים אצל היצרן.'),
          ('כמה עולה ואפשר לקבל הדגמה?', 'המחיר תלוי בתצורה ובאביזרים. לקבלת הצעת מחיר ולתיאום הדגמה השאירו פרטים או התקשרו לעמירם 050-917-6111 או לאינה 054-936-9742.'),
        ]
        positions = '<div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 max-w-5xl mx-auto">' + ''.join(
            f'<div class="bg-card rounded-2xl border border-border/50 p-4"><h3 class="text-base font-bold mb-1" {C}>{a}</h3><p class="text-sm text-muted-foreground">{b}</p></div>'
            for a, b in [('טיפול ידני', 'Manual therapy'), ('הזרקה', 'Injection'), ('הטיה', 'Tilting'), ('בדיקה', 'Exam')]) + '</div>'
        feats = '<div class="grid md:grid-cols-3 gap-6">' + ''.join(
            f'<div class="bg-card rounded-2xl border border-border/50 p-6"><h3 class="text-base font-bold mb-2" {C}>{a}</h3>{small(b)}</div>'
            for a, b in [
                ('הגבהה מארבעה צדדים', 'מתג כולל נוח לכוונון גובה, מכל אחד מארבעת צדי המיטה.'),
                ('נעילה כוללת של הגלגלים', 'נועלים ומשחררים את כל הגלגלים בבת אחת — קיבוע מיידי, והזזה כשצריך.'),
                ('מתג DP', 'מתג שליטה פשוט לתפעול, לפי תיאור היצרן.'),
            ]) + '</div>'
        body = hero(f'TTM Series — {code}', 'מיטת טיפול ידני וקלינית',
                    importer(f'מיטת הטיפול {code}', f'The {code} is a Treatment Therapy Medical table from 01M, Korea, for manual therapy and clinical use.')
                    + f'<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6">{diff_body} מקטעי הצוואר, הגב והגוף התחתון מתכווננים, ופותחים מגוון מנחים לטיפול ידני, לכירופרקטיקה, לסלינג, לעיסוי ולטיפול מנואלי.</p>',
                    img, alt, w, h, crisp=True)
        body += sec('סדרת TTM', p('TTM — Treatment Therapy Medical Table. ראשי התיבות מייצגים טיפול, תרפיה ורפואה: מיטת טיפול ידני וקלינית מקצועית, שתוכננה לעמוד בסטנדרט בינלאומי.')
                    + p('פרט אחר פרט. מקטעי הצוואר, הגב והגוף התחתון מתכווננים, ופותחים מגוון מנחים — לטיפול ידני, לכירופרקטיקה, לסלינג, לעיסוי ולטיפול מנואלי.'))
        body += sec(diff_title, p(diff_body) + p('הדגם המקביל בסדרה: ' + L(other_href, other_name) + '.'), alt=True, id_='difference')
        body += sec('מה יש במיטה', feats, id_='features')
        body += sec('מנחים שמופיעים בקטלוג', positions + p('המנחים מוצגים בקטלוג כדוגמה לטווח העבודה. הבחירה במנח ובפרוטוקול היא של המטפל.'), alt=True, id_='positions')
        body += sec(f'{code} מול הדגם השני בסדרה', table(['', 'TTM-3', 'TTM-5'], [
            ['מקטע הראש', 'פתח פנים', 'תומכי זרועות בצדדים, בלי פתח פנים'],
            ['הגבהה', 'מתג כולל מארבעה צדדים', 'מתג כולל מארבעה צדדים'],
            ['גלגלים', 'נעילה כוללת', 'נעילה כוללת'],
            ['מתג', 'DP', 'DP'],
            ['מידות בקטלוג', 'לא הודפסו', 'לא הודפסו'],
        ]), id_='specs')
        body += sec('למי המיטה מתאימה', ul([
            'קליניקות פיזיותרפיה וכירופרקטיקה שעובדות בטיפול ידני.',
            'חדרי טיפול שצריכים לשנות גובה מכל צד של המיטה, בלי לעבור לעמדה אחת.',
            'מרפאות שמשלבות בדיקה, הזרקה, הטיה וטיפול מנואלי על אותה מיטה.',
            'צוות שמזיז את המיטה בין חדרים וצריך לנעול את כל הגלגלים בבת אחת.',
        ]))
        body += faqsec(faq)
        body += inquiry(code, path)
        body += disclaimer(disc)
        body += related([(other_name, other_href), ('Zerovity R9-4', '/product/zerovity-r9-4'), ('Zerovity R9-5', '/product/zerovity-r9-5'),
                         ('מיטה כירופרקטית Raphael', '/chiropractic-beds'), ('מיטה רובוטית טיפולית', '/product/robotic-bed'),
                         ('מכשירים לקליניקות', '/clinic-equipment')])
        og_image(code, 'מיטת טיפול ידני', img.lstrip('/'), f'og/product-{file.split("/")[-1].replace(".html","")}.jpg')
        og = f'og/product-{file.split("/")[-1].replace(".html","")}.jpg'
        ld = [bc('מכשירים לקליניקות', '/clinic-equipment', code, path), faqld(faq),
              product_ld(f'TTM Series {code}', [code, 'Treatment Therapy Medical Table'], code,
                         desc, path, 'TTM', [BASE + '/' + og, BASE + img],
                         [('סדרה', 'TTM'), ('הגבהה', 'מתג כולל מארבעה צדדים'), ('גלגלים', 'נעילה כוללת'), ('הבדל נראה', diff_title)])]
        write_page(path, file, title, desc, og, f'{code} — איי גרופ', ld, body)
        return title, desc, og

    ttm_page('TTM-3', '/product/ttm-3', 'product/ttm-3.html', t3,
             'מיטת טיפול TTM-3 עם פתח פנים במקטע הראש', wt3, ht3,
             'פתח פנים במקטע הראש',
             'ב-TTM-3 למקטע הראש יש פתח פנים, לעבודה כשהמטופל שוכב על הבטן והפנים נשענות בפתח.',
             '/product/ttm-5', 'TTM-5 — תומכי זרועות')
    ttm_page('TTM-5', '/product/ttm-5', 'product/ttm-5.html', t5,
             'מיטת טיפול TTM-5 עם תומכי זרועות בצדדים', wt5, ht5,
             'תומכי זרועות בצדדים',
             'ב-TTM-5 למקטע הראש יש תומכי זרועות בצדדים, ואין פתח פנים.',
             '/product/ttm-3', 'TTM-3 — פתח פנים')

    # homepage cards — first row of the catalog
    cards = (
      f'<!-- {MARK_CARDS}:start -->'
      + home_card('/product/zerovity-r9-4', 'zerovity-r9-4', 'Zerovity R9-4', 'מערכת סלינג תלוית תקרה',
                  'תרגול ושיקום בסלינג, תנופה קדימה ואחורה, התקנה לתקרה.',
                  r94, 'Zerovity R9-4 מערכת סלינג תלוית תקרה', w94, h94)
      + home_card('/product/zerovity-r9-5', 'zerovity-r9-5', 'Zerovity R9-5', 'מערכת סלינג על סטנד עצמאי',
                  'אותה מערכת תלת־כיוונית, על סטנד, בלי תלייה מהתקרה.',
                  r95, 'Zerovity R9-5 מערכת סלינג על סטנד עצמאי', w95, h95)
      + home_card('/product/ttm-3', 'ttm-3', 'TTM-3', 'מיטת טיפול עם פתח פנים',
                  'מיטת טיפול ידני מסדרת TTM, הגבהה מארבעה צדדים ופתח פנים.',
                  t3, 'מיטת טיפול TTM-3 עם פתח פנים', wt3, ht3)
      + home_card('/product/ttm-5', 'ttm-5', 'TTM-5', 'מיטת טיפול עם תומכי זרועות',
                  'מיטת TTM לטיפול ידני, עם תומכי זרועות בצדדים ונעילת גלגלים כוללת.',
                  t5, 'מיטת טיפול TTM-5 עם תומכי זרועות', wt5, ht5)
      + f'<!-- {MARK_CARDS}:end -->'
    )
    s = open('index.html', encoding='utf-8').read()
    s = re.sub(rf'<!-- {MARK_CARDS}:start -->.*?<!-- {MARK_CARDS}:end -->', '', s, flags=re.S)
    i = s.find('<section id="products"')
    g = s.find('<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">', i)
    assert g != -1
    g_end = g + len('<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">')
    s = s[:g_end] + cards + s[g_end:]
    note = (
      f'<!-- {MARK_HOME}:start --><p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-4 max-w-4xl mx-auto">'
      'חדש מקטלוג 01M: ' + L('/product/zerovity-r9-4', 'Zerovity R9-4') + ' (סלינג לתקרה), '
      + L('/product/zerovity-r9-5', 'Zerovity R9-5') + ' (סלינג על סטנד), '
      + L('/product/ttm-3', 'מיטת TTM-3') + ' ו' + L('/product/ttm-5', 'מיטת TTM-5')
      + '. כל דגם בעמוד משלו.</p>'
      f'<!-- {MARK_HOME}:end -->'
    )
    s = re.sub(rf'<!-- {MARK_HOME}:start -->.*?<!-- {MARK_HOME}:end -->', '', s, flags=re.S)
    k = s.find('id="home-more"')
    assert k != -1
    endp = s.find('</p>', k)
    s = s[:endp + 4] + note + s[endp + 4:]
    open('index.html', 'w', encoding='utf-8').write(s)
    print('patched index.html')

    clinic = (
      f'<!-- {MARK_CLINIC}:start --><section id="01m-2026" class="py-12 bg-secondary/30">{W}'
      f'<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" {C}>סלינג Zerovity ומיטות טיפול TTM</h2>'
      f'<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6 max-w-4xl mx-auto text-center">ארבעה דגמים חדשים מקטלוג 01M 2026, מבית היצרן של מיטות Raphael. לכל דגם עמוד משלו, עם מפרט וטופס פנייה.</p>'
      '<div class="grid md:grid-cols-2 lg:grid-cols-4 gap-6">'
      + ''.join(
          f'<a href="{href}" class="bg-card rounded-2xl border border-border/50 p-6 block hover:shadow-lg transition-shadow">'
          f'<span class="flex items-center justify-center aspect-[4/3] mb-4 rounded-xl" style="background-color: rgb(232, 238, 245);">'
          f'<img loading="lazy" decoding="async" width="{w}" height="{h}" src="{src}" alt="{esc(alt)}" class="w-auto h-auto max-w-full max-h-full object-contain" style="max-width:min(100%,{w}px);max-height:{h}px"></span>'
          f'<h3 class="text-base font-bold mb-2" {C}>{title}</h3><p class="text-sm text-muted-foreground leading-relaxed">{text}</p></a>'
          for href, title, text, src, alt, w, h in [
              ('/product/zerovity-r9-4', 'Zerovity R9-4', 'מערכת סלינג תלוית תקרה, עם מדור שומרים על עמוד השדרה בחיים.', r94, 'Zerovity R9-4', w94, h94),
              ('/product/zerovity-r9-5', 'Zerovity R9-5', 'אותה מערכת על סטנד עצמאי, בלי תלייה מהתקרה.', r95, 'Zerovity R9-5', w95, h95),
              ('/product/ttm-3', 'TTM-3', 'מיטת טיפול ידני עם פתח פנים והגבהה מארבעה צדדים.', t3, 'TTM-3', wt3, ht3),
              ('/product/ttm-5', 'TTM-5', 'מיטת טיפול ידני עם תומכי זרועות ונעילת גלגלים כוללת.', t5, 'TTM-5', wt5, ht5),
          ])
      + '</div></div></section>'
      f'<!-- {MARK_CLINIC}:end -->'
    )
    c = open('clinic-equipment.html', encoding='utf-8').read()
    c = re.sub(rf'<!-- {MARK_CLINIC}:start -->.*?<!-- {MARK_CLINIC}:end -->', '', c, flags=re.S)
    i = c.find('<section id="ce-bytype"')
    assert i != -1
    c = c[:i] + clinic + c[i:]
    open('clinic-equipment.html', 'w', encoding='utf-8').write(c)
    print('patched clinic-equipment.html')

    foot_links = [
        ('/product/zerovity-r9-4', 'Zerovity R9-4 — סלינג לתקרה'),
        ('/product/zerovity-r9-5', 'Zerovity R9-5 — סלינג על סטנד'),
        ('/product/ttm-3', 'מיטת טיפול TTM-3'),
        ('/product/ttm-5', 'מיטת טיפול TTM-5'),
    ]
    insert = f'<!-- {MARK_FOOT}:start -->' + ''.join(
        f'<li><a class="text-sm text-background/50 hover:text-primary transition-colors" href="{u}">{t}</a></li>'
        for u, t in foot_links) + f'<!-- {MARK_FOOT}:end -->'
    n = 0
    for f in glob.glob('*.html') + glob.glob('product/*.html') + glob.glob('kin/*.html') + glob.glob('kin/product/*.html') + glob.glob('blog/*.html') + glob.glob('thank-you/*.html'):
        h = open(f, encoding='utf-8').read()
        h2 = re.sub(rf'<!-- {MARK_FOOT}:start -->.*?<!-- {MARK_FOOT}:end -->', '', h, flags=re.S)
        if 'footlinks:start' not in h2:
            continue
        h2 = h2.replace('<!-- footlinks:start -->', '<!-- footlinks:start -->' + insert, 1)
        if h2 != h:
            open(f, 'w', encoding='utf-8').write(h2); n += 1
    print('footer links', n)

    sm = open('sitemap.xml', encoding='utf-8').read()
    for loc in ['/product/zerovity-r9-4', '/product/zerovity-r9-5', '/product/ttm-3', '/product/ttm-5']:
        url = BASE + loc
        row = f'  <url><loc>{url}</loc><lastmod>{TODAY}</lastmod></url>\n'
        if url not in sm:
            sm = sm.replace('</urlset>', row + '</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
    if os.path.exists('tools/seo/production/sitemap.xml'):
        open('tools/seo/production/sitemap.xml', 'w', encoding='utf-8').write(sm)

    ll = open('llms.txt', encoding='utf-8').read()
    block = (
        '- Zerovity R9-4 — מערכת סלינג תלוית תקרה (01M): https://i-group.co.il/product/zerovity-r9-4\n'
        '- Zerovity R9-5 — מערכת סלינג על סטנד עצמאי (01M): https://i-group.co.il/product/zerovity-r9-5\n'
        '- TTM-3 — מיטת טיפול ידני עם פתח פנים (01M): https://i-group.co.il/product/ttm-3\n'
        '- TTM-5 — מיטת טיפול ידני עם תומכי זרועות (01M): https://i-group.co.il/product/ttm-5\n'
    )
    if 'zerovity-r9-4' not in ll:
        ll = ll.replace('- Raphael 707 —', block + '- Raphael 707 —', 1)
    else:
        ll = re.sub(r'- Zerovity R9-4 —.*\n- Zerovity R9-5 —.*\n- TTM-3 —.*\n- TTM-5 —.*\n', block, ll, count=1)
    open('llms.txt', 'w', encoding='utf-8').write(ll)

    pages = json.load(open('tools/seo/pages.json', encoding='utf-8'))
    pages['product__zerovity-r9-4.html'] = {"t": "Zerovity R9-4 — מערכת סלינג תלוית תקרה לשיקום | איי גרופ",
        "d": desc_of('r94'), "p": 1, "name": "Zerovity R9-4", "img": "assets/img/zerovity-r9-4.webp", "og": "og/product-zerovity-r9-4.jpg"}
    # fix properly below
    pages['product__zerovity-r9-4.html'] = {
        "t": "Zerovity R9-4 — מערכת סלינג תלוית תקרה לשיקום | איי גרופ",
        "d": "Zerovity System 3way SET דגם R9-4: מערכת סלינג לשיקום בהתקנת תקרה, מבית 01M. מידות, Master Sling ומדור שומרים על עמוד השדרה בחיים.",
        "p": 1, "name": "Zerovity R9-4", "img": "assets/img/zerovity-r9-4.webp", "og": "og/product-zerovity-r9-4.jpg"}
    pages['product__zerovity-r9-5.html'] = {
        "t": "Zerovity R9-5 — מערכת סלינג על סטנד עצמאי | איי גרופ",
        "d": "Zerovity System 3way SET דגם R9-5: גרסת הסטנד העצמאי של מערכת הסלינג לשיקום מבית 01M.",
        "p": 1, "name": "Zerovity R9-5", "img": "assets/img/zerovity-r9-5.webp", "og": "og/product-zerovity-r9-5.jpg"}
    pages['product__ttm-3.html'] = {
        "t": "מיטת טיפול TTM-3 — טיפול ידני וקליני | איי גרופ",
        "d": "TTM-3 מסדרת TTM של 01M: מיטת טיפול ידני עם פתח פנים, הגבהה מארבעה צדדים ונעילת גלגלים כוללת.",
        "p": 1, "name": "TTM-3", "img": "assets/img/ttm-3.webp", "og": "og/product-ttm-3.jpg"}
    pages['product__ttm-5.html'] = {
        "t": "מיטת טיפול TTM-5 — טיפול ידני וקליני | איי גרופ",
        "d": "TTM-5 מסדרת TTM של 01M: מיטת טיפול ידני עם תומכי זרועות, הגבהה מארבעה צדדים ונעילת גלגלים כוללת.",
        "p": 1, "name": "TTM-5", "img": "assets/img/ttm-5.webp", "og": "og/product-ttm-5.jpg"}
    json.dump(pages, open('tools/seo/pages.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('pages.json updated')

def desc_of(_):
    return ''

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sz = prepare_images()
    build(sz)
