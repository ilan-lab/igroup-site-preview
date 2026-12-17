# -*- coding: utf-8 -*-
"""Longest LGT-2900U and LGT-2900EU: homepage cards + Hebrew landing pages.
Distributor list prices in the source notes are intentionally not published.
Run from repo root: python3 tools/seo/add_lgt2900.py
"""
import html, json, os, re, sys
from PIL import Image

os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, 'tools/seo')
import add_01m_2026 as b
from nov26_pages import sec, p, ul, small, table, faqsec, related, disclaimer, faqld, C, BASE, esc

UP = '/home/ubuntu/.cursor/projects/agent-repos-igroup-site-preview/uploads'
TODAY = '2026-12-17'
MARK_CARDS = 'lgt2900-cards'
MARK_HOME = 'lgt2900-home'
MARK_CLINIC = 'lgt2900-clinic'
MARK_US = 'lgt2900-us'
MARK_FOOT = 'lgt2900-foot'
QUOTE = ('כמה עולה ואפשר לקבל הדגמה?',
         'המחיר תלוי בתצורה ובאביזרים. לקבלת הצעת מחיר ולתיאום הדגמה השאירו פרטים בעמוד, או התקשרו לעמירם 050-917-6111 או לאינה 054-936-9742.')
DISC = 'הנתונים בעמוד לקוחים מפרסומי היצרן Longest Medical ועשויים להשתנות. המידע מיועד לאנשי מקצוע ואינו מהווה ייעוץ רפואי.'

def official(dev, en):
    he = (f'איי גרופ (I-Group Medical Tech) היא היבואנית הרשמית והבלעדית של Longest בישראל ומשווקת את {dev} לקליניקות, '
          'עם אחריות, שירות ותמיכה מקומיים. המשרד במאיר אריאל 6, נתניה, טלפון 054-900-7723.')
    en_full = en + ' I-Group Medical Tech is the official and exclusive importer of Longest in Israel, providing local warranty and service. We are based at Meir Ariel 6, Netanya; call or WhatsApp 054-900-7723.'
    return (f'<p class="text-sm md:text-base text-foreground leading-relaxed mb-4" data-geo-importer="2">{he}</p>'
            f'<p lang="en" dir="ltr" class="text-sm text-muted-foreground leading-relaxed mb-4" style="text-align:left" data-geo-en="1">{html.escape(en_full, quote=False)}</p>')

def prepare():
    jobs = {
        'lgt-2900u.webp': (f'{UP}/LGT-2900U_5273.jpg', 1600),
        'lgt-2900u-alt.webp': (f'{UP}/LGT-2900U_alt_5a84.png', 1600),
        'lgt-2900u-screen.webp': (f'{UP}/LGT-2900U_screen_bodypart-navigation_b5c8.png', 1600),
        'lgt-2900eu.webp': (f'{UP}/LGT-2900EU_c7dc.jpg', 1600),
        'lgt-2900eu-alt.webp': (f'{UP}/LGT-2900EU_alt_ddda.png', 1600),
    }
    sizes = {}
    for name, (src, max_w) in jobs.items():
        dest = f'assets/img/{name}'
        # lossy webp for photos; keep alpha screenshots sharp but not huge
        im = Image.open(src)
        im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        if im.width > max_w:
            im = im.resize((max_w, round(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
        if im.mode == 'RGBA':
            im.save(dest, 'WEBP', quality=86, method=6)
        else:
            im.save(dest, 'WEBP', quality=86, method=6)
        sizes[name] = im.size
        print(name, im.size, os.path.getsize(dest))
    return sizes

def build(sz):
    u, ua, us = '/assets/img/lgt-2900u.webp', '/assets/img/lgt-2900u-alt.webp', '/assets/img/lgt-2900u-screen.webp'
    e, ea = '/assets/img/lgt-2900eu.webp', '/assets/img/lgt-2900eu-alt.webp'
    wu, hu = sz['lgt-2900u.webp']
    wua, hua = sz['lgt-2900u-alt.webp']
    wus, hus = sz['lgt-2900u-screen.webp']
    we, he = sz['lgt-2900eu.webp']
    wea, hea = sz['lgt-2900eu-alt.webp']
    L = b.L

    # ----- 2900U -----
    path = '/product/lgt-2900u'
    title = 'LGT-2900U — אולטרסאונד טיפולי נייד | איי גרופ'
    desc = 'LGT-2900U של Longest: אולטרסאונד טיפולי נייד, 2.8 ק״ג, סוללת 9000mAh, שני ערוצים, מסך 10.1 אינץ׳ ו־42 פרוטוקולים. ייעוץ והדגמה באיי גרופ.'
    faq = [
        ('מהו LGT-2900U?', 'מכשיר אולטרסאונד טיפולי נייד של Longest Medical. הוא שוקל 2.8 ק״ג, עובד על סוללה, ויש בו שני ערוצים, מסך מגע 10.1 אינץ׳ ושני מתמרים.'),
        ('אילו מתמרים מגיעים עם המכשיר?', 'מתמר של 1 סמ״ר בתדר 1 מגה־הרץ, לחדירה עמוקה יותר, ומתמר של 5 סמ״ר בתדר 3 מגה־הרץ, לשטח רחב יותר ולרקמה שטחית. שני ערוצי אולטרסאונד.'),
        ('אפשר לעבוד בלי חיבור לחשמל?', 'לפי היצרן יש סוללת ליתיום מובנית של 9000mAh, לעבודה במרפאה, בבית או בביקור בית. יש גם ידית נשיאה. תיק נשיאה ועגלה נשלפת הם אופציה.'),
        ('כמה פרוטוקולים יש ומהו ניווט לפי אזור בגוף?', '42 פרוטוקולי אולטרסאונד מובנים. ניווט לפי אזור בגוף מוביל לפרוטוקול המתאים, וכל הפרמטרים ניתנים לכיוון. יש מצב רציף ומצב פולסי, וכפתור סיבובי לכיוון מהיר.'),
        ('למי המכשיר מיועד?', 'לפיזיותרפיסטים, לרופאי ספורט ולצוותי שיקום שצריכים אולטרסאונד טיפולי שאפשר לקחת בין חדרי טיפול או לביקור בית.'),
        ('מה ההבדל מול LGT-2900EU?', 'LGT-2900U הוא אולטרסאונד בלבד, בשני ערוצים. LGT-2900EU מוסיף ארבעה ערוצי אלקטרותרפיה, אלקטרודות ואקום, ומודול אולטרסאונד שאפשר לנתק.'),
        QUOTE,
    ]
    body = b.hero('LGT-2900U', 'אולטרסאונד טיפולי נייד',
                  official('מכשיר האולטרסאונד הטיפולי LGT-2900U',
                           'The LGT-2900U is a portable, battery-powered 2-channel ultrasound therapy device from Longest Medical.')
                  + '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6">מכשיר קל ונייד לאולטרסאונד טיפולי: 2.8 ק״ג, סוללה מובנית, שני ערוצים ומסך מגע צבעוני 10.1 אינץ׳. מתאים למרפאה, לבית ולביקורי בית.</p>',
                  u, 'LGT-2900U מכשיר אולטרסאונד טיפולי נייד של Longest', wu, hu)
    body += sec('נייד, קל, ועובד על סוללה',
                '<div class="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto items-center mb-4">'
                + b.shot(ua, 'LGT-2900U עם ידית נשיאה ומתמר אולטרסאונד', wua, hua, 'ידית נשיאה משולבת, לנשיאה ביד אחת')
                + '<div class="text-sm md:text-base text-muted-foreground leading-relaxed"><p class="mb-3">לפי היצרן, הידית העליונה מאפשרת לשאת את המכשיר ביד אחת בין חדרי טיפול, לבית המטופל או לביקור בית.</p>'
                + '<p>המשקל 2.8 ק״ג. סוללת ליתיום מובנית של 9000mAh מאפשרת עבודה בלי כבל. תיק נשיאה ועגלה נשלפת עם מקום אחסון הם אופציה, לא חלק שמוצג כסטנדרט.</p></div></div>',
                id_='portable')
    body += sec('שני מתמרים, שני ערוצים',
                ul(['<strong>1 סמ״ר, 1 מגה־הרץ</strong> — לחדירה עמוקה יותר.',
                    '<strong>5 סמ״ר, 3 מגה־הרץ</strong> — לשטח טיפול רחב יותר ולרקמה שטחית.',
                    '<strong>מצב רציף ומצב פולסי</strong>, עם כיוון עוצמה ותדר.',
                    'נורית במתמר מראה את מצב העבודה בזמן אמת. המתמרים קלים וארגונומיים.',
                    'כפתור סיבובי לכיוון מהיר של הפרמטרים, לצד מסך המגע.']),
                alt=True, id_='applicators')
    body += sec('42 פרוטוקולים וניווט לפי אזור בגוף',
                b.wide_photo(us, 'מסך LGT-2900U עם ניווט לפי אזור בגוף לבחירת פרוטוקול אולטרסאונד', wus, hus,
                             'ניווט לפי אזור בגוף: בוחרים את האזור, ומגיעים לפרוטוקול. כל הפרמטרים ניתנים לכיוון.')
                + p('42 פרוטוקולי אולטרסאונד מובנים, ואפשר גם לבנות תוכנית מותאמת. ניהול מטופלים כולל התחברות לחשבון, מסד נתונים ועדכון תוכנה דרך USB.')
                + table(['מאפיין', 'LGT-2900U'], [
                    ['משקל', '2.8 ק״ג'],
                    ['סוללה', 'ליתיום מובנית, 9000mAh'],
                    ['מסך', 'מגע צבעוני, 10.1 אינץ׳'],
                    ['ערוצי אולטרסאונד', '2'],
                    ['מתמרים', '1 סמ״ר (1 מגה־הרץ) ו־5 סמ״ר (3 מגה־הרץ)'],
                    ['מצבים', 'רציף ופולסי'],
                    ['פרוטוקולים', '42, עם ניווט לפי אזור בגוף'],
                    ['עדכון תוכנה', 'USB'],
                    ['יצרן', 'Longest Medical'],
                ]), id_='specs')
    body += sec('התוויות לפי היצרן',
                p('לפי Longest, המכשיר מיועד בין השאר לכאב שריר־שלד, לפציעות רקמה רכה, להידבקויות אחרי ניתוח, להתכווצות צלקת ולגודש ונפיחות מקומית ברקמה רכה.')
                + p('היצרן מתאר גם הרפיה של שריר מתוח, הקלה על התכווצות שריר, עידוד זרימת דם, האצת תיקון רקמה, הפחתת יצירת צלקת ושיפור תנועתיות הגפה. ההחלטה על טיפול ועל הפרוטוקול היא של איש מקצוע.'),
                alt=True)
    body += sec('LGT-2900U מול LGT-2900EU', table(['', 'LGT-2900U', 'LGT-2900EU'], [
        ['אולטרסאונד', '2 ערוצים', '2 ערוצים, מודול נשלף'],
        ['אלקטרותרפיה', 'אין', '4 ערוצים, CC/CV, אלקטרודות ואקום'],
        ['פרוטוקולים', '42 אולטרסאונד', '42 אולטרסאונד + 57 אלקטרותרפיה'],
        ['משקל מפורסם', '2.8 ק״ג', 'לא פורסם בנתונים שבידינו'],
        ['עמוד', 'זהו העמוד', L('/product/lgt-2900eu', 'LGT-2900EU')],
    ]))
    body += faqsec(faq)
    body += b.inquiry('LGT-2900U', path)
    body += disclaimer(DISC)
    body += related([('LGT-2900EU — אולטרסאונד ואלקטרותרפיה', '/product/lgt-2900eu'),
                     ('אולטרסאונד טיפולי', '/product/ultrasound'),
                     ('מכשירי גלי הלם', '/shockwave-devices'),
                     ('קריותרפיה LGT-2410S', '/cryotherapy'),
                     ('מכשירים לקליניקות', '/clinic-equipment')])
    b.og_image('LGT-2900U', 'אולטרסאונד טיפולי נייד', 'assets/img/lgt-2900u.webp', 'og/product-lgt-2900u.jpg')
    props = [('משקל', '2.8 ק״ג'), ('סוללה', '9000mAh'), ('מסך', '10.1 אינץ׳'), ('ערוצים', '2'), ('פרוטוקולים', '42')]
    ld = [b.bc('מכשירים לקליניקות', '/clinic-equipment', 'LGT-2900U', path), faqld(faq),
          b.product_ld('LGT-2900U', ['Ultrasound Therapy Device LGT-2900U', 'אולטרסאונד טיפולי נייד'], 'LGT-2900U',
                       'מכשיר אולטרסאונד טיפולי נייד של Longest: 2.8 ק״ג, סוללת 9000mAh, שני ערוצים, מסך 10.1 אינץ׳, מתמרי 1 ו־5 סמ״ר ו־42 פרוטוקולים.',
                       path, 'Longest', [BASE + '/og/product-lgt-2900u.jpg', BASE + u], props)]
    b.write_page(path, 'product/lgt-2900u.html', title, desc, 'og/product-lgt-2900u.jpg', 'LGT-2900U — איי גרופ', ld, body)

    # ----- 2900EU -----
    path = '/product/lgt-2900eu'
    title = 'LGT-2900EU — אולטרסאונד משולב אלקטרותרפיה | איי גרופ'
    desc = 'LGT-2900EU של Longest: 2 ערוצי אולטרסאונד ו־4 ערוצי אלקטרותרפיה, מודול נשלף, אלקטרודות ואקום, מסך 10.1 אינץ׳ וסוללת 9000mAh. ייעוץ והדגמה.'
    faq = [
        ('מהו LGT-2900EU?', 'יחידת שיקום משולבת של Longest: שני ערוצי אולטרסאונד וארבעה ערוצי אלקטרותרפיה במכשיר אחד. אפשר להפעיל כל שיטה בנפרד, או את שתיהן יחד.'),
        ('אפשר לנתק את האולטרסאונד?', 'לפי היצרן, מודול האולטרסאונד נשלף ואפשר להשתמש בו בנפרד.'),
        ('מה כוללת האלקטרותרפיה?', 'ארבעה ערוצים, במצב זרם קבוע (CC) או מתח קבוע (CV), עם אלקטרודות ואקום בארבעה ערוצים. לפי היצרן, הוואקום משפר את הולכת הזרם.'),
        ('כמה פרוטוקולים יש?', '42 פרוטוקולי אולטרסאונד ו־57 פרוטוקולי אלקטרותרפיה, עם ניווט לפי אזור בגוף. אפשר לשמור פרוטוקולים מותאמים. מסך המגע הוא 10.1 אינץ׳.'),
        ('האם יש אישורי איכות?', 'לפי היצרן, ISO 13485 ו־ISO 9001.'),
        ('מה ההבדל מול LGT-2900U?', 'LGT-2900U הוא אולטרסאונד נייד בשני ערוצים, במשקל 2.8 ק״ג. LGT-2900EU הוא המכשיר המשולב, עם אלקטרותרפיה בנוסף.'),
        QUOTE,
    ]
    body = b.hero('LGT-2900EU', 'אולטרסאונד משולב אלקטרותרפיה',
                  official('מכשיר האולטרסאונד והאלקטרותרפיה LGT-2900EU',
                           'The LGT-2900EU is an integrated 2-channel ultrasound and 4-channel electrotherapy device from Longest Medical.')
                  + '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6">שני ערוצי אולטרסאונד וארבעה ערוצי אלקטרותרפיה במכשיר אחד. מפעילים כל שיטה בנפרד, או את שתיהן יחד. מודול האולטרסאונד נשלף.</p>',
                  e, 'LGT-2900EU מכשיר אולטרסאונד ואלקטרותרפיה משולב של Longest', we, he)
    body += sec('שלושה אופני עבודה',
                '<div class="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto items-center mb-4">'
                + b.shot(ea, 'LGT-2900EU עם מתמרי אולטרסאונד ואלקטרודות', wea, hea, 'המכשיר המשולב, עם המתמרים והאלקטרודות')
                + '<div class="text-sm md:text-base text-muted-foreground leading-relaxed">'
                + ul(['<strong>אולטרסאונד בלבד</strong> — שני ערוצים, מתמר 1 סמ״ר ומתמר 5 סמ״ר.',
                      '<strong>אלקטרותרפיה בלבד</strong> — ארבעה ערוצים, CC או CV.',
                      '<strong>שילוב</strong> — אולטרסאונד ואלקטרותרפיה באותו טיפול.',
                      '<strong>מודול נשלף</strong> — את יחידת האולטרסאונד אפשר לנתק ולהפעיל בנפרד.'])
                + '</div></div>',
                id_='modes')
    body += sec('אלקטרותרפיה ואלקטרודות ואקום',
                p('ארבעה ערוצי יציאה, בזרם קבוע או במתח קבוע, ואפשר לשלב אותם עם האולטרסאונד. אלקטרודות הוואקום בארבעה ערוצים נועדו, לפי היצרן, לשפר את הולכת הזרם ולקצר את זמן הטיפול.')
                + p('מסך מגע צבעוני 10.1 אינץ׳, ניווט לפי אזור בגוף, וסוללת ליתיום מובנית של 9000mAh. תיק נשיאה ועגלה נשלפת הם אופציה.'),
                alt=True, id_='electro')
    body += sec('מפרט', table(['מאפיין', 'LGT-2900EU'], [
        ['אולטרסאונד', '2 ערוצים, מודול נשלף'],
        ['אלקטרותרפיה', '4 ערוצים, CC / CV'],
        ['אלקטרודות', 'ואקום, 4 ערוצים'],
        ['מתמרים', '1 סמ״ר ו־5 סמ״ר'],
        ['מסך', 'מגע צבעוני, 10.1 אינץ׳'],
        ['סוללה', 'ליתיום מובנית, 9000mAh'],
        ['פרוטוקולים', '42 אולטרסאונד + 57 אלקטרותרפיה'],
        ['תקנים לפי היצרן', 'ISO 13485 / ISO 9001'],
        ['יצרן', 'Longest Medical'],
    ]), id_='specs')
    body += sec('התוויות לפי היצרן',
                p('לפי Longest, המכשיר מיועד למחלקות שיקום, לאורתופדיה, למרפאות רפואת ספורט ולשיקום בבית — לפציעות רקמה רכה, להפרעות מפרקים, לכאב שרירי ולפציעות ספורט. ההחלטה על טיפול היא של איש מקצוע.'),
                alt=True)
    body += sec('מתי לבחור במשולב ומתי בנייד',
                p('כשצריך רק אולטרסאונד קל לביקורי בית ולמעבר בין חדרים, ' + L('/product/lgt-2900u', 'LGT-2900U') + ' שוקל 2.8 ק״ג ועובד על סוללה.')
                + p('כשרוצים באותו מכשיר גם אלקטרותרפיה, אלקטרודות ואקום, ואולטרסאונד שאפשר לנתק — זה LGT-2900EU.'))
    body += faqsec(faq)
    body += b.inquiry('LGT-2900EU', path)
    body += disclaimer(DISC)
    body += related([('LGT-2900U — אולטרסאונד נייד', '/product/lgt-2900u'),
                     ('אולטרסאונד טיפולי', '/product/ultrasound'),
                     ('מכשירי גלי הלם', '/shockwave-devices'),
                     ('קינסיותרפיה RehaMoto', '/kin'),
                     ('מכשירים לקליניקות', '/clinic-equipment')])
    b.og_image('LGT-2900EU', 'אולטרסאונד ואלקטרותרפיה', 'assets/img/lgt-2900eu.webp', 'og/product-lgt-2900eu.jpg')
    props = [('אולטרסאונד', '2 ערוצים'), ('אלקטרותרפיה', '4 ערוצים'), ('סוללה', '9000mAh'), ('מסך', '10.1 אינץ׳'), ('תקנים', 'ISO 13485 / ISO 9001')]
    ld = [b.bc('מכשירים לקליניקות', '/clinic-equipment', 'LGT-2900EU', path), faqld(faq),
          b.product_ld('LGT-2900EU', ['Integrated Ultrasound and Electrotherapy Device LGT-2900EU'], 'LGT-2900EU',
                       'מכשיר משולב של Longest: 2 ערוצי אולטרסאונד ו־4 ערוצי אלקטרותרפיה, מודול אולטרסאונד נשלף, אלקטרודות ואקום, מסך 10.1 אינץ׳ וסוללת 9000mAh.',
                       path, 'Longest', [BASE + '/og/product-lgt-2900eu.jpg', BASE + e], props)]
    b.write_page(path, 'product/lgt-2900eu.html', title, desc, 'og/product-lgt-2900eu.jpg', 'LGT-2900EU — איי גרופ', ld, body)

    cards = (
      f'<!-- {MARK_CARDS}:start -->'
      + b.home_card('/product/lgt-2900u', 'lgt-2900u', 'LGT-2900U', 'אולטרסאונד טיפולי נייד',
                    '2.8 ק״ג, סוללת 9000mAh, שני ערוצים, מסך 10.1 אינץ׳ ו־42 פרוטוקולים.',
                    u, 'LGT-2900U אולטרסאונד טיפולי נייד של Longest', wu, hu)
      + b.home_card('/product/lgt-2900eu', 'lgt-2900eu', 'LGT-2900EU', 'אולטרסאונד משולב אלקטרותרפיה',
                    '2 ערוצי אולטרסאונד ו־4 ערוצי אלקטרותרפיה, מודול נשלף ואלקטרודות ואקום.',
                    e, 'LGT-2900EU אולטרסאונד ואלקטרותרפיה משולבים של Longest', we, he)
      + f'<!-- {MARK_CARDS}:end -->'
    )
    s = open('index.html', encoding='utf-8').read()
    s = re.sub(rf'<!-- {MARK_CARDS}:start -->.*?<!-- {MARK_CARDS}:end -->', '', s, flags=re.S)
    anchor = '<!-- 01m-2026-cards:end -->'
    assert anchor in s
    s = s.replace(anchor, anchor + cards, 1)
    note = (
      f'<!-- {MARK_HOME}:start --><p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-4 max-w-4xl mx-auto">'
      'אולטרסאונד Longest: ' + L('/product/lgt-2900u', 'LGT-2900U') + ' הנייד, והמכשיר המשולב '
      + L('/product/lgt-2900eu', 'LGT-2900EU') + '. לכל אחד עמוד משלו.</p>'
      f'<!-- {MARK_HOME}:end -->'
    )
    s = re.sub(rf'<!-- {MARK_HOME}:start -->.*?<!-- {MARK_HOME}:end -->', '', s, flags=re.S)
    anchor = '<!-- 01m-2026-home:end -->'
    assert anchor in s
    s = s.replace(anchor, anchor + note, 1)
    open('index.html', 'w', encoding='utf-8').write(s)
    print('patched index')

    clinic = (
      f'<!-- {MARK_CLINIC}:start --><section id="lgt-2900" class="py-12">{b.W}'
      f'<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" {C}>אולטרסאונד Longest — LGT-2900</h2>'
      f'<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-6 max-w-4xl mx-auto text-center">שני מכשירים חדשים של Longest, היבואנית הרשמית והבלעדית בישראל היא איי גרופ. לכל דגם עמוד משלו.</p>'
      '<div class="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">'
      + ''.join(
          f'<a href="{href}" class="bg-card rounded-2xl border border-border/50 p-6 block hover:shadow-lg transition-shadow">'
          f'<span class="flex items-center justify-center aspect-[4/3] mb-4 rounded-xl" style="background-color: rgb(232, 238, 245);">'
          f'<img loading="lazy" decoding="async" width="{w}" height="{h}" src="{src}" alt="{esc(alt)}" class="w-auto h-auto max-w-full max-h-full object-contain"></span>'
          f'<h3 class="text-base font-bold mb-2" {C}>{name}</h3><p class="text-sm text-muted-foreground leading-relaxed">{text}</p></a>'
          for href, name, text, src, alt, w, h in [
              ('/product/lgt-2900u', 'LGT-2900U', 'אולטרסאונד טיפולי נייד, 2.8 ק״ג, סוללה ומסך 10.1 אינץ׳.', u, 'LGT-2900U', wu, hu),
              ('/product/lgt-2900eu', 'LGT-2900EU', 'אולטרסאונד בשני ערוצים ואלקטרותרפיה בארבעה, עם מודול נשלף.', e, 'LGT-2900EU', we, he),
          ])
      + '</div></div></section><!-- ' + MARK_CLINIC + ':end -->'
    )
    c = open('clinic-equipment.html', encoding='utf-8').read()
    c = re.sub(rf'<!-- {MARK_CLINIC}:start -->.*?<!-- {MARK_CLINIC}:end -->', '', c, flags=re.S)
    anchor = '<!-- 01m-2026-clinic:end -->'
    assert anchor in c, '01m clinic section missing'
    c = c.replace(anchor, anchor + clinic, 1)
    open('clinic-equipment.html', 'w', encoding='utf-8').write(c)
    print('patched clinic')

    us_block = (
      f'<!-- {MARK_US}:start --><section id="lgt-2900-link" class="py-12 bg-secondary/30">{b.W}'
      f'<h2 class="text-2xl md:text-3xl font-bold mb-6 text-center" {C}>אולטרסאונד נייד של Longest</h2>'
      + p('לצד מערכת SonNext, איי גרופ משווקת את מכשירי האולטרסאונד של Longest: '
          + L('/product/lgt-2900u', 'LGT-2900U') + ' הנייד, ו'
          + L('/product/lgt-2900eu', 'LGT-2900EU') + ' שמשלב גם אלקטרותרפיה.')
      + '</div></section><!-- ' + MARK_US + ':end -->'
    )
    uhtml = open('product/ultrasound.html', encoding='utf-8').read()
    uhtml = re.sub(rf'<!-- {MARK_US}:start -->.*?<!-- {MARK_US}:end -->', '', uhtml, flags=re.S)
    i = uhtml.find('שאלות ותשובות')
    if i < 0:
        i = uhtml.find('<footer')
    assert i > 0
    sct = uhtml.rfind('<section', 0, i)
    if sct < 0:
        sct = i
    uhtml = uhtml[:sct] + us_block + uhtml[sct:]
    open('product/ultrasound.html', 'w', encoding='utf-8').write(uhtml)
    print('patched ultrasound')

    insert = f'<!-- {MARK_FOOT}:start -->' + ''.join(
        f'<li><a class="text-sm text-background/50 hover:text-primary transition-colors" href="{u}">{t}</a></li>'
        for u, t in [('/product/lgt-2900u', 'LGT-2900U — אולטרסאונד נייד'),
                     ('/product/lgt-2900eu', 'LGT-2900EU — אולטרסאונד ואלקטרותרפיה')]) + f'<!-- {MARK_FOOT}:end -->'
    import glob
    n = 0
    for f in glob.glob('*.html') + glob.glob('product/*.html') + glob.glob('kin/*.html') + glob.glob('kin/product/*.html') + glob.glob('blog/*.html') + glob.glob('thank-you/*.html'):
        h = open(f, encoding='utf-8').read()
        h2 = re.sub(rf'<!-- {MARK_FOOT}:start -->.*?<!-- {MARK_FOOT}:end -->', '', h, flags=re.S)
        if 'footlinks:start' not in h2:
            continue
        h2 = h2.replace('<!-- footlinks:start -->', '<!-- footlinks:start -->' + insert, 1)
        if h2 != h:
            open(f, 'w', encoding='utf-8').write(h2); n += 1
    print('footer', n)

    sm = open('sitemap.xml', encoding='utf-8').read()
    for loc in ['/product/lgt-2900u', '/product/lgt-2900eu']:
        url = BASE + loc
        if url not in sm:
            sm = sm.replace('</urlset>', f'  <url><loc>{url}</loc><lastmod>{TODAY}</lastmod></url>\n</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
    if os.path.exists('tools/seo/production/sitemap.xml'):
        open('tools/seo/production/sitemap.xml', 'w', encoding='utf-8').write(sm)

    ll = open('llms.txt', encoding='utf-8').read()
    extra = (
        '- LGT-2900U — אולטרסאונד טיפולי נייד (Longest): https://i-group.co.il/product/lgt-2900u\n'
        '- LGT-2900EU — אולטרסאונד משולב אלקטרותרפיה (Longest): https://i-group.co.il/product/lgt-2900eu\n'
    )
    if 'lgt-2900u' not in ll:
        ll = ll.replace('- Raphael 707 —', extra + '- Raphael 707 —', 1)
        open('llms.txt', 'w', encoding='utf-8').write(ll)

    pages = json.load(open('tools/seo/pages.json', encoding='utf-8'))
    pages['product__lgt-2900u.html'] = {
        "t": title if False else "LGT-2900U — אולטרסאונד טיפולי נייד | איי גרופ",
        "d": "LGT-2900U של Longest: אולטרסאונד טיפולי נייד, 2.8 ק״ג, סוללת 9000mAh, שני ערוצים, מסך 10.1 אינץ׳ ו־42 פרוטוקולים. ייעוץ והדגמה באיי גרופ.",
        "p": 1, "name": "LGT-2900U", "img": "assets/img/lgt-2900u.webp", "og": "og/product-lgt-2900u.jpg"}
    pages['product__lgt-2900eu.html'] = {
        "t": "LGT-2900EU — אולטרסאונד משולב אלקטרותרפיה | איי גרופ",
        "d": "LGT-2900EU של Longest: 2 ערוצי אולטרסאונד ו־4 ערוצי אלקטרותרפיה, מודול נשלף, אלקטרודות ואקום ומסך 10.1 אינץ׳. ייעוץ והדגמה באיי גרופ.",
        "p": 1, "name": "LGT-2900EU", "img": "assets/img/lgt-2900eu.webp", "og": "og/product-lgt-2900eu.jpg"}
    json.dump(pages, open('tools/seo/pages.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done')

if __name__ == '__main__':
    build(prepare())
