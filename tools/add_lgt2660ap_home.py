#!/usr/bin/env python3
"""Add the Fast Therapies (Italy, ENF devices) section right after the LGT-2660AP section.
Add the LGT-2660AP (PEMF electromagnetic stimulator) to the home page: a feature section
right after #products and a card at the start of the products grid. Idempotent.
The landing-page URL lives in ONE place: LGT2660_LANDING_URL below. Change it and rerun."""
import re, sys

# ---- LGT2660_LANDING_URL (single source of truth; permanent subdomain not chosen yet) ----
LGT2660_LANDING_URL = "https://lgt2660-igroup.pages.dev/"
# ---------------------------------------------------------------------------------------


PAGE = "index.html"
ARROW = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-arrow-left w-4 h-4">'
         '<path d="m12 19-7-7 7-7"></path><path d="M19 12H5"></path></svg>')
CHECK = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" class="w-4 h-4" aria-hidden="true"><path d="M20 6 9 17l-5-5"></path></svg>')

def benefit(t):
    return ('<li class="flex items-start gap-3 text-base md:text-lg text-foreground/80 leading-relaxed">'
            '<span class="mt-1 flex-shrink-0 inline-flex items-center justify-center w-6 h-6 rounded-full bg-primary/10 text-primary">' + CHECK + '</span>'
            '<span>' + t + '</span></li>')

# ---- FAST_THERAPIES_URL (single source of truth for the Fast Therapies section) ----
FAST_THERAPIES_URL = "https://fast.i-group.co.il/"
# ---------------------------------------------------------------------------------

FAST_SECTION = (
 '<!-- fast-therapies-home:start -->'
 '<!-- FAST_THERAPIES_URL = ' + FAST_THERAPIES_URL + ' (change in tools/add_lgt2660ap_home.py and rerun) -->'
 '<section id="fast-therapies" class="py-20 md:py-28 bg-background relative border-t border-border" dir="rtl">'
 '<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">'
 '<div class="grid grid-cols-1 md:grid-cols-2 gap-10 lg:gap-16 items-center">'
 '<div class="relative order-1">'
 '<a href="' + FAST_THERAPIES_URL + '" class="group block relative overflow-hidden rounded-3xl border border-border/50 shadow-xl shadow-primary/10" aria-label="Fast Therapies: מכשירי ENF, לאתר">'
 '<img src="/assets/img/fast-therapies-enf-feature.webp" width="1000" height="1100" loading="lazy" decoding="async" alt="מכשיר ENF Studio של Fast Therapies על עגלה עם מסך, תוצרת איטליה" class="w-full h-auto transition-transform duration-700 group-hover:scale-105">'
 '</a></div>'
 '<div class="order-2">'
 '<div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-primary/10 border border-primary/20 mb-6"><div class="w-1.5 h-1.5 rounded-full bg-primary"></div>'
 '<span class="text-xs font-semibold tracking-wide" style="color: rgb(11, 94, 215);">Fast Therapies · תוצרת איטליה · אלקטרותרפיה אדפטיבית</span></div>'
 '<h2 class="text-3xl md:text-5xl font-bold text-primary mb-4 leading-tight">Fast Therapies<br><span class="text-foreground">מכשירי ENF לפיזיותרפיה ולרפואה.</span></h2>'
 '<p class="text-lg text-muted-foreground leading-relaxed mb-6">מכשירים רפואיים מבוססי ENF מבית Fast Therapies, תוצרת איטליה, לפיזיותרפיה, לרפואה, לאסתטיקה ולוטרינריה. Fast Therapies מיוצגת בישראל על ידי I-Group Medical Tech.</p>'
 '<ul class="space-y-3 mb-8">'
 + benefit('אלקטרותרפיה אדפטיבית: ה־ENF מפיק צורות גל שמשתנות אוטומטית בהתאם לשינויים בעכבת העור, על בסיס משוב (Feedback)')
 + benefit('מגוון מכשירי ENF לתחומים מקצועיים שונים: פיזיותרפיה, רפואה כללית, אסתטיקה ו־Wellness ווטרינריה')
 + '</ul>'
 '<a href="' + FAST_THERAPIES_URL + '" class="inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-base font-semibold transition-colors shadow bg-primary hover:bg-primary/90 text-primary-foreground h-12 px-8" data-product="fast-therapies">'
 '<span>לאתר Fast Therapies</span>' + ARROW.replace('w-4 h-4', 'w-5 h-5') + '</a>'
 '</div></div></div></section>'
 '<!-- fast-therapies-home:end -->'
)

SECTION = (
 '<!-- lgt2660ap-home:start -->'
 '<!-- LGT2660_LANDING_URL = ' + LGT2660_LANDING_URL + ' (change in tools/add_lgt2660ap_home.py and rerun) -->'
 '<section id="lgt-2660ap" class="py-20 md:py-28 bg-secondary/30 relative border-t border-border" dir="rtl">'
 '<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">'
 '<div class="grid grid-cols-1 lg:grid-cols-2 gap-10 lg:gap-16 items-center">'
 '<div class="relative order-1 md:order-2">'
 '<a href="' + LGT2660_LANDING_URL + '" class="group block relative overflow-hidden rounded-3xl border border-border/50 shadow-xl shadow-primary/10" aria-label="LGT-2660AP: לפרטים ותיאום הדגמה">'
 '<img src="/assets/img/lgt-2660ap-feature.webp" width="1100" height="1100" loading="lazy" decoding="async" alt="מכשיר הטיפול האלקטרומגנטי הממוקד LGT-2660 עם שני אפליקטורים על עגלה" class="w-full h-auto transition-transform duration-700 group-hover:scale-105">'
 '<div class="absolute top-5 -right-16 rotate-45 bg-orange-500 text-white text-lg font-bold px-20 py-2 shadow-lg">חדש</div>'
 '</a></div>'
 '<div class="order-2 md:order-1">'
 '<div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-primary/10 border border-primary/20 mb-6"><div class="w-1.5 h-1.5 rounded-full bg-primary"></div>'
 '<span class="text-xs font-semibold tracking-wide" style="color: rgb(11, 94, 215);">חדש בקטלוג · טיפול אלקטרומגנטי ממוקד PEMF</span></div>'
 '<h2 class="text-3xl md:text-5xl font-bold text-primary mb-4 leading-tight">LGT-2660AP<br><span class="text-foreground">טיפול אלקטרומגנטי ממוקד.<br>שירות חדש וייחודי לקליניקה שלכם.</span></h2>'
 '<p class="text-lg text-muted-foreground leading-relaxed mb-6">מכשיר לטיפול אלקטרומגנטי ממוקד ופועם (PEMF) לשיקום שריר־שלד, מבית Longest. טיפול לא פולשני שמשתלב לצד הטיפולים הקיימים בקליניקה, ומרחיב את סל השירותים שלכם.</p>'
 '<ul class="space-y-3 mb-8">'
 + benefit('שדה אלקטרומגנטי פועם שמגיע לעומק השריר, העצב והעצם, בלי מגע פולשני')
 + benefit('מסך מגע צבעוני 15.6 אינץ׳, פרוטוקולים מוכנים ומותאמים אישית וזרוע אוניברסלית למיקום האפליקטור')
 + benefit('מתאים לקליניקות פיזיותרפיה, שיקום ורפואת ספורט, עם ליווי, הדרכה ותמיכה של I-Group')
 + '</ul>'
 '<a href="' + LGT2660_LANDING_URL + '" class="inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-base font-semibold transition-colors shadow bg-primary hover:bg-primary/90 text-primary-foreground h-12 px-8" data-product="lgt-2660ap">'
 '<span>לפרטים ותיאום הדגמה</span>' + ARROW.replace('w-4 h-4', 'w-5 h-5') + '</a>'
 '</div></div></div></section>'
 '<!-- lgt2660ap-home:end -->'
)

CARD = (
 '<!-- lgt2660ap-card:start -->'
 '<div style=""><a class="group block relative overflow-hidden rounded-2xl bg-card border border-border/50 hover:border-primary/30 transition-all duration-500 hover:shadow-xl hover:shadow-primary/10 hover:-translate-y-1" dir="rtl" href="' + LGT2660_LANDING_URL + '" data-product="lgt-2660ap">'
 '<div class="relative aspect-square overflow-hidden flex items-center justify-center" style="background-color: rgb(232, 238, 245);">'
 '<img loading="lazy" decoding="async" width="1000" height="1000" src="/assets/img/lgt-2660ap-card.webp" alt="LGT-2660AP מכשיר לטיפול אלקטרומגנטי ממוקד לשיקום שריר־שלד – איי גרופ" class="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105">'
 '<div class="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent transition-opacity duration-500 opacity-0"></div>'
 '<div class="absolute top-5 -right-16 rotate-45 bg-orange-500 text-white text-lg font-bold px-20 py-2 shadow-lg">חדש</div></div>'
 '<div class="p-5 sm:p-6"><div class="flex items-start justify-between gap-2 mb-1"><h3 class="text-lg font-bold group-hover:text-primary transition-colors duration-300" style="color: rgb(11, 94, 215);">LGT-2660AP</h3></div>'
 '<p class="text-xs font-semibold mb-3 text-primary/70">טיפול אלקטרומגנטי ממוקד (PEMF) לשיקום שריר־שלד</p>'
 '<p class="text-xs leading-relaxed line-clamp-2 text-muted-foreground">מכשיר לטיפול אלקטרומגנטי ממוקד ולא פולשני, שירות חדש וייחודי לקליניקה שלכם, לקליניקות פיזיותרפיה, שיקום ורפואת ספורט</p>'
 '<div class="flex items-center gap-2 mt-4 text-sm font-semibold transition-all duration-300 group-hover:gap-3 text-primary"><span>לפרטים ותיאום הדגמה</span>' + ARROW + '</div></div></a></div>'
 '<!-- lgt2660ap-card:end -->'
)

def main():
    s = open(PAGE, encoding="utf-8").read()
    s = re.sub(r'<!-- lgt2660ap-home:start -->.*?<!-- lgt2660ap-home:end -->', '', s, flags=re.S)
    s = re.sub(r'<!-- lgt2660ap-card:start -->.*?<!-- lgt2660ap-card:end -->', '', s, flags=re.S)
    # card: first item in the products grid
    i = s.find('<section id="products"')
    g = s.find('<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">', i)
    assert i != -1 and g != -1, "products grid not found"
    g_end = g + len('<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">')
    s = s[:g_end] + CARD + s[g_end:]
    # section: right after the products section closes
    i = s.find('<section id="products"')
    j = s.find('</section>', i) + len('</section>')
    s = s[:j] + SECTION + s[j:]
    s = re.sub(r'<!-- fast-therapies-home:start -->.*?<!-- fast-therapies-home:end -->', '', s, flags=re.S)
    k = s.find('<!-- lgt2660ap-home:end -->') + len('<!-- lgt2660ap-home:end -->')
    s = s[:k] + FAST_SECTION + s[k:]
    open(PAGE, "w", encoding="utf-8").write(s)
    print("ok: card + LGT section + Fast Therapies section; landing URL =", LGT2660_LANDING_URL, "; fast URL =", FAST_THERAPIES_URL)

if __name__ == "__main__":
    main()
