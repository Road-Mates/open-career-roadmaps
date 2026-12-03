"""Shared constants and text helpers for the export and the renderer (Python 3 stdlib only)."""

import html
import re

SITE = "https://roadmates.co"
REPO_URL = "https://github.com/road-mates/open-career-roadmaps"
PAGES_URL = "https://road-mates.github.io/open-career-roadmaps/"

# The categories of the All roadmaps page on roadmates.co, in its order (Road Mates src/lib/road-categories.ts).
# A road whose category is unknown goes under "more", last.
CATEGORIES = [
    {"slug": "tech-data", "label": "Tech & Data"},
    {"slug": "engineering", "label": "Engineering & Trades"},
    {"slug": "health", "label": "Health & Medicine"},
    {"slug": "business", "label": "Business, Finance & Law"},
    {"slug": "marketing-media", "label": "Marketing, Media & Writing"},
    {"slug": "art-design", "label": "Art, Design & Food"},
    {"slug": "music-performance", "label": "Music & Performance"},
    {"slug": "sports-games", "label": "Sports, Fitness & Games"},
    {"slug": "languages-tests", "label": "Languages & Exams"},
    {"slug": "education", "label": "Education & Academia"},
    {"slug": "moving-abroad", "label": "Moving Abroad"},
    {"slug": "aviation-public-service", "label": "Aviation & Public Service"},
    {"slug": "more", "label": "More roads"},
]
_ORDER = {c["slug"]: i for i, c in enumerate(CATEGORIES)}

# Resources: the road page shows the first 4 official resources of a phase (OFFICIAL_RESOURCES_PER_PHASE). "Free"
# keeps the types that are openable at no cost; books are usually paid, a person or "other" is not a resource to open.
RESOURCES_SHOWN_PER_PHASE = 4
FREE_TYPES = {"doc", "course", "video", "podcast", "community", "tool", "article"}

UTM_GITHUB = "utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps"
UTM_PAGES = "utm_source=github-pages&utm_medium=referral&utm_campaign=open-roadmaps"

# Words written in capitals or their own case (as on roadmates.co, src/lib/road-categories.ts).
PROPER = {
    "ai": "AI", "cfa": "CFA", "dj": "DJ", "gmat": "GMAT", "gre": "GRE", "hvac": "HVAC", "it": "IT", "mma": "MMA",
    "phd": "PhD", "qa": "QA", "sat": "SAT", "seo": "SEO", "uk": "UK", "us": "US", "ui/ux": "UI/UX", "3d": "3D",
    "devops": "DevOps", "e-commerce": "E-commerce", "ielts-ready": "IELTS-ready", "toefl-ready": "TOEFL-ready",
    "esports": "Esports", "ux": "UX", "ui": "UI",
}
SMALL = {"and", "or", "of", "the", "for", "in", "on", "to", "a", "an"}
NUMBERS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine",
           10: "Ten", 11: "Eleven", 12: "Twelve"}


def slugify(name):
    """The road slug transform of roadmates.co (src/lib/slug.ts)."""
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", name.lower().strip()))


def display_name(name):
    """A name as a title, as roadmates.co shows it; a word already written with inner capitals (SQL, PhD) is kept."""
    words = name.strip().split()
    out = []
    for i, word in enumerate(words):
        lower = word.lower()
        if lower in PROPER:
            out.append(PROPER[lower])
        elif any(c.isupper() for c in word[1:]):
            out.append(word)
        elif i > 0 and lower in SMALL:
            out.append(lower)
        else:
            out.append(lower[:1].upper() + lower[1:])
    return " ".join(out)


def with_article(name):
    """"a data scientist", "an AI engineer", "a UK skilled worker", "an SEO specialist"."""
    name = name.strip()
    first = re.split(r"[\s/-]", name, maxsplit=1)[0]
    if len(first) >= 2 and first.isupper():  # an acronym is read letter by letter: the article follows the letter's name
        an = first[0] in "AEFHILMNORSX"
    else:
        lower = name.lower()
        an = bool(re.match(r"^[aeiou]", lower)) and not re.match(r"^(uni|use|usu|uti|eu|one)", lower)
    return f"{'an' if an else 'a'} {name}"


def summary(title, phase_names):
    """The one-line summary: generated from the phases (never the guide's text)."""
    n = len(phase_names)
    count = NUMBERS.get(n, str(n))
    noun = "phase" if n == 1 else "phases"
    if n == 1:
        return f"One phase: {phase_names[0].strip()}."
    return f"{count} {noun}, from {phase_names[0].strip()} to {phase_names[-1].strip()}."


def category_order(slug):
    return _ORDER.get(slug, len(CATEGORIES))


def category_label(slug):
    return CATEGORIES[_ORDER[slug]]["label"] if slug in _ORDER else "More roads"


def with_utm(url, utm):
    return f"{url}{'&' if '?' in url else '?'}{utm}"


def esc(text):
    return html.escape(text, quote=True)


def md_text(text):
    """Text safe inside Markdown (tables and links): no raw HTML, no table breaks, no link breaks."""
    return (text.replace("\\", "\\\\").replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")
            .replace("<", "&lt;").replace(">", "&gt;").replace("\n", " ").strip())


def embed_iframe(road):
    """The iframe snippet (the same frame roadmates.co's own Embed button gives), plus a plain followed link."""
    name = road["title"]
    return (
        f'<iframe src="{esc(road["embed_url"])}" title="{esc(name)} roadmap — Road Mates" width="100%" height="560" '
        f'style="border:0;border-radius:16px;max-width:720px" loading="lazy"></iframe>\n'
        f'<p><a href="{esc(road["url"])}">{esc(name)} roadmap</a> by <a href="{SITE}">Road Mates</a></p>'
    )


def embed_card(road):
    """A link card with no iframe and no script, for platforms that strip iframes (Medium, Substack, some CMSs)."""
    n = len(road["phases"])
    first, last = road["phases"][0]["name"], road["phases"][-1]["name"]
    return (
        f'<a href="{esc(road["url"])}" style="display:block;max-width:560px;padding:18px 20px;border:1px solid #332c26;'
        f'border-radius:14px;background:#0d0b09;color:#ece7df;text-decoration:none;font:15px/1.45 system-ui,sans-serif">'
        f'<span style="display:block;font:600 11px/1 ui-monospace,monospace;letter-spacing:.18em;text-transform:uppercase;'
        f'color:#e8552d">Career roadmap · {n} phases</span>'
        f'<strong style="display:block;font-size:19px;margin:8px 0 4px">How to become {esc(with_article(road["title"]))}</strong>'
        f'<span style="display:block;color:#9c9082">{esc(first)} → … → {esc(last)}</span>'
        f'<span style="display:block;margin-top:10px;color:#d9b978">See the full roadmap on Road Mates →</span></a>'
    )


def attribution_html(road=None):
    """The CC BY 4.0 credit line reusers paste (a normal, followed link to roadmates.co)."""
    lic = '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>'
    if road:
        return (f'<p>Roadmap: <a href="{esc(road["url"])}">{esc(road["title"])} roadmap</a> by '
                f'<a href="{SITE}">Road Mates</a>, licensed under {lic}.</p>')
    return (f'<p>Career roadmaps by <a href="{SITE}">Road Mates</a> '
            f'(<a href="{REPO_URL}">Open Career Roadmaps</a>), licensed under {lic}.</p>')
