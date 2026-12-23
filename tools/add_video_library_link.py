"""Add the I-Group video library link sitewide (idempotent).

Inserts https://amiram.i-group.co.il into:
- desktop nav (mobile menu clones nav anchors at runtime)
- footer quick-nav
- homepage #home-more strip

Run from repo root: python3 tools/add_video_library_link.py
"""
import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HREF = "https://amiram.i-group.co.il"
NAV_LABEL = "סרטונים"
FOOT_LABEL = "סרטוני וידאו"
NAVCLS = (
    "px-4 py-2 text-sm font-medium rounded-lg transition-all duration-300 "
    "text-white/70 hover:text-white hover:bg-white/10"
)
NAV_LINK = (
    f'<a href="{HREF}" target="_blank" rel="noopener noreferrer" '
    f'class="{NAVCLS}">{NAV_LABEL}</a>'
)
FOOT_LINK = (
    f'<li><a href="{HREF}" target="_blank" rel="noopener noreferrer" '
    f'class="text-sm text-background/50 hover:text-primary transition-colors">'
    f"{FOOT_LABEL}</a></li>"
)
HOME_BLOCK = (
    "<!-- video-library-home:start -->"
    '<p class="text-sm md:text-base text-muted-foreground leading-relaxed mb-4 max-w-4xl mx-auto">'
    "סרטוני מכשירים וטיפולים לצפייה ולשיתוף: "
    f'<a href="{HREF}" target="_blank" rel="noopener noreferrer" class="underline" '
    'style="color: rgb(11, 94, 215);">סרטוני וידאו</a>.'
    "</p>"
    "<!-- video-library-home:end -->"
)

NAV_ANCHORS = (
    ">בלוג</a>",
    ">קינסיותרפיה</a>",
)
FOOT_MARKERS = (
    '<li><a href="#contact" class="text-sm text-background/50 hover:text-primary transition-colors">צור קשר</a></li>',
    '<li><a href="/#contact" class="text-sm text-background/50 hover:text-primary transition-colors">צור קשר</a></li>',
)


def html_files():
    patterns = (
        "*.html",
        "product/*.html",
        "kin/*.html",
        "kin/product/*.html",
        "blog/*.html",
        "thank-you/*.html",
    )
    files = []
    for pat in patterns:
        files.extend(glob.glob(os.path.join(ROOT, pat)))
    return sorted(set(files))


def add_nav(h):
    if HREF in h and NAV_LABEL in h and 'class="' + NAVCLS + '">' + NAV_LABEL in h:
        return h
    if 'class="hidden md:flex items-center gap-1"' not in h:
        return h
    for anchor in NAV_ANCHORS:
        if anchor in h:
            return h.replace(anchor, anchor + NAV_LINK, 1)
    return h


def add_footer(h):
    if FOOT_LABEL in h and HREF in h and "ניווט מהיר" in h:
        # still insert if this page has the footer but not the new item
        if FOOT_LINK in h:
            return h
    if "ניווט מהיר" not in h:
        return h
    if FOOT_LINK in h:
        return h
    for marker in FOOT_MARKERS:
        if marker in h:
            return h.replace(marker, FOOT_LINK + marker, 1)
    return h


def add_home(h, rel):
    if rel != "index.html":
        return h
    if "<!-- video-library-home:start -->" in h:
        return h
    marker = "<!-- eswt-home:end -->"
    if marker in h:
        return h.replace(marker, marker + HOME_BLOCK, 1)
    return h


def main():
    n = 0
    skipped = []
    for path in html_files():
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        h = open(path, encoding="utf-8").read()
        if "http-equiv=\"refresh\"" in h or "העמוד עבר" in h:
            continue
        orig = h
        h = add_nav(h)
        h = add_footer(h)
        h = add_home(h, rel)
        if h != orig:
            open(path, "w", encoding="utf-8").write(h)
            n += 1
        elif 'class="hidden md:flex items-center gap-1"' in orig and HREF not in h:
            skipped.append(rel)
    print("updated", n, "pages")
    if skipped:
        print("nav present but link not added:", skipped)


if __name__ == "__main__":
    main()
