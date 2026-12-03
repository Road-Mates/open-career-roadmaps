#!/usr/bin/env python3
"""Render README.md's generated blocks, roads/<slug>.md and the docs/ site from data/roads.json.

Idempotent and deterministic. Only the parts between `<!-- BEGIN GENERATED:<name> -->` and
`<!-- END GENERATED:<name> -->` are rewritten in README.md and roads/*.md; everything outside them (the README's
prose, each road's "Sticking points") is hand-written and kept. docs/*.html and docs/assets/embeds.json are fully
generated.

A road that is gone from data/roads.json: its file is deleted when its Sticking points are empty; when they hold
contributions the render fails and names the file, so the content is moved by hand and never lost silently.

  python3 scripts/render.py           write
  python3 scripts/render.py --check   exit 1 if any generated file is out of date (verify.sh runs this)
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roadlib import (  # noqa: E402
    PAGES_URL, REPO_URL, RESOURCE_TYPE_LABELS, SITE, UTM_GITHUB, UTM_PAGES, attribution_html, embed_card, embed_iframe, esc, md_text,
    with_article, with_utm,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "roads.json"
ROADS_DIR = ROOT / "roads"
DOCS = ROOT / "docs"
README = ROOT / "README.md"

HOME_GITHUB = with_utm(SITE + "/", UTM_GITHUB)
HOME_PAGES = with_utm(SITE + "/", UTM_PAGES)
BLOCK = re.compile(r"(<!-- BEGIN GENERATED:(?P<name>[a-z-]+)[^>]*-->)\n(?P<body>.*?)(<!-- END GENERATED:(?P=name) -->)", re.S)
STICKING_PLACEHOLDER = "_None yet."


class RenderError(Exception):
    pass


# ───────────────────────────────────────────────────────────────── generated blocks
def begin(name, note="generated from data/roads.json by scripts/render.py; edit outside these markers"):
    return f"<!-- BEGIN GENERATED:{name} — {note} -->"


def end(name):
    return f"<!-- END GENERATED:{name} -->"


def block(name, body):
    return f"{begin(name)}\n{body.rstrip()}\n{end(name)}"


def replace_blocks(text, blocks, where):
    """Rewrite each named block in `text`; every block must already be there exactly once."""
    for name, body in blocks.items():
        found = [m for m in BLOCK.finditer(text) if m.group("name") == name]
        if len(found) != 1:
            raise RenderError(f"{where}: expected one GENERATED:{name} block, found {len(found)} (restore its markers)")
        m = found[0]
        text = text[: m.start()] + block(name, body) + text[m.end():]
    return text


def gh_anchor(heading):
    """The anchor GitHub gives a Markdown heading."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


# ───────────────────────────────────────────────────────────────── roads/<slug>.md
def road_body(road, cat_label):
    gh = lambda u: with_utm(u, UTM_GITHUB)  # noqa: E731
    n = len(road["phases"])
    lines = [
        f"# {md_text(road['title'])} roadmap",
        "",
        f"> {md_text(road['summary'])}",
        "",
        f"**Category:** [{md_text(cat_label)}](../README.md#{gh_anchor(cat_label)}) · **Phases:** {n} · "
        f"**Full roadmap:** [roadmates.co/roadmaps/{road['slug']}]({gh(road['url'])})",
        "",
        "## Phases",
        "",
        "| # | Phase | Typical time | Done when |",
        "|---:|---|---|---|",
    ]
    for p in road["phases"]:
        lines.append(f"| {p['position']} | [{md_text(p['name'])}]({gh(p['url'])}) | {md_text(p['duration'] or '—')} | "
                     f"{md_text(p['done_when'] or '—')} |")
    lines += ["", "## Phase by phase"]
    for p in road["phases"]:
        lines += ["", f"### {p['position']}. {md_text(p['name'])}", ""]
        if p["description"]:
            lines += [md_text(p["description"]), ""]
        facts = []
        if p["duration"]:
            facts.append(f"**Typical time:** {md_text(p['duration'])}")
        if p["done_when"]:
            facts.append(f"**Done when:** {md_text(p['done_when'])}")
        if facts:
            lines += [" · ".join(facts), ""]
        if p["sticking_points"]:
            lines += ["**Where people get stuck:**", ""] + [f"- {md_text(b)}" for b in p["sticking_points"]] + [""]
        if p["resources"]:
            lines += ["**Resources:**", ""] + [resource_line(r) for r in p["resources"]] + [""]
        lines.append(f"[This phase on Road Mates →]({gh(p['url'])})")
    if road["road_resources"]:
        lines += ["", "## Resources for the whole road", ""] + [resource_line(r) for r in road["road_resources"]]
    lines += [
        "",
        "## Go deeper on Road Mates",
        "",
        f"- **[The full {md_text(road['title'])} roadmap]({gh(road['url'])})**: every phase, what you do in it, "
        "and its resources. Join the road free and walk it with a coach.",
    ]
    if road["guide_url"]:
        lines.append(f"- **[How to become {md_text(with_article(road['title']))}]({gh(road['guide_url'])})**: the full guide.")
    lines += [
        "",
        "## Put this roadmap on your site",
        "",
        "<details>",
        "<summary>Embed (an iframe that stays up to date)</summary>",
        "",
        "```html",
        embed_iframe(road),
        "```",
        "",
        "</details>",
        "",
        "<details>",
        "<summary>Link card (no iframe, for Medium, Substack and site builders that strip iframes)</summary>",
        "",
        "```html",
        embed_card(road),
        "```",
        "",
        "</details>",
    ]
    return "\n".join(lines)


def resource_line(r):
    label = RESOURCE_TYPE_LABELS.get(r["type"] or "")
    title = f"[{md_text(r['title'])}]({r['url']})" if r["url"] else md_text(r["title"])
    tail = (f" ({label})" if label else "") + (f": {md_text(r['note'])}" if r["note"] else "")
    return f"- {title}{tail}"


def footer_body(road):
    return (
        "---\n\n"
        f"<sub>Phases and resources are exported weekly from [Road Mates]({SITE}); fix a phase by "
        f"[opening an issue]({REPO_URL}/issues/new?template=fix-phase.yml&road={road['slug']}). "
        "Content is [CC BY 4.0](../LICENSE): [credit Road Mates](../ATTRIBUTION.md) with a link to "
        f"[{road['url'].replace('https://', '')}]({road['url']}).</sub>"
    )


def sticking_section(road):
    first = road["phases"][0]
    return "\n".join([
        "## Sticking points",
        "",
        "<!-- Where do people get stuck on this road, and what got them past it? Add one line under this heading:",
        f"- **Phase {first['position']}, {first['name']}:** what blocked you. What got you past it.",
        "Keep it to your own experience, one or two sentences. See CONTRIBUTING.md. -->",
        "",
        f"{STICKING_PLACEHOLDER} Stuck somewhere on this road, or got past a wall? "
        f"[Add it](../CONTRIBUTING.md#add-a-sticking-point) or "
        f"[suggest it in an issue]({REPO_URL}/issues/new?template=sticking-point.yml&road={road['slug']})._",
    ])


def new_road_file(road, cat_label):
    return "\n\n".join([
        block("road", road_body(road, cat_label)),
        sticking_section(road),
        block("footer", footer_body(road)),
    ]) + "\n"


def render_road_file(road, cat_label, existing):
    if existing is None:
        return new_road_file(road, cat_label)
    return replace_blocks(existing, {"road": road_body(road, cat_label), "footer": footer_body(road)}, f"roads/{road['slug']}.md")


def has_contributions(text):
    """Whether a road file's Sticking points hold anything beyond the generated invitation."""
    m = re.search(r"^## Sticking points\s*$(?P<body>.*?)(?=^## |<!-- BEGIN GENERATED:|\Z)", text, re.S | re.M)
    if not m:
        return False
    body = re.sub(r"<!--.*?-->", "", m.group("body"), flags=re.S)
    rest = [ln for ln in body.splitlines() if ln.strip() and not ln.strip().startswith(STICKING_PLACEHOLDER)]
    return bool(rest)


# ───────────────────────────────────────────────────────────────── README blocks
def readme_blocks(data):
    roads, cats = data["roads"], data["categories"]
    n_phases = sum(len(r["phases"]) for r in roads)
    thousands = lambda n: format(n, ",").replace(",", "%2C")  # noqa: E731  (a comma, URL-encoded for shields.io)
    badge = lambda label, msg, color: f"https://img.shields.io/badge/{label}-{msg}-{color}?style=flat-square"  # noqa: E731
    stats = "\n".join([
        '<p align="center">',
        f'  <a href="#the-roadmaps"><img src="{badge("roadmaps", thousands(len(roads)), "e8552d")}" alt="{len(roads):,} roadmaps"></a>',
        f'  <a href="#the-roadmaps"><img src="{badge("phases", thousands(n_phases), "b8975a")}" alt="{n_phases:,} phases"></a>',
        f'  <a href="LICENSE"><img src="{badge("content", "CC%20BY%204.0", "3e5c6b")}" alt="Content: CC BY 4.0"></a>',
        f'  <a href="CONTRIBUTING.md"><img src="{badge("PRs", "welcome", "2ea043")}" alt="PRs welcome"></a>',
        f'  <a href="{HOME_GITHUB}"><img src="{badge("built%20by", "Road%20Mates", "0d0b09")}" alt="Built by Road Mates"></a>',
        "</p>",
        "",
        f'<p align="center"><b>{len(roads)} careers, {n_phases:,} phases.</b> For every phase: what you do, how long it '
        "typically takes, and the proof that shows it's done.</p>",
    ])
    jump = " · ".join(f"[{md_text(c['label'])}](#{gh_anchor(c['label'])}) ({c['roads']})" for c in cats)
    parts = [f"**Jump to:** {jump}", ""]
    for c in cats:
        parts += [f"### {c['label']}", "", "| Career | Phases | Done when you can show (last phase) | Full roadmap |", "|---|---:|---|---|"]
        for r in (r for r in roads if r["category"] == c["slug"]):
            last = r["phases"][-1]["done_when"] or "—"
            parts.append(f"| [{md_text(r['title'])}](roads/{r['slug']}.md) | {len(r['phases'])} | {md_text(last)} | "
                         f"[Open ↗]({with_utm(r['url'], UTM_GITHUB)}) |")
        parts += ["", '<p align="right"><a href="#the-roadmaps">back to the index ↑</a></p>', ""]
    return {"stats": stats, "index": "\n".join(parts)}


# ───────────────────────────────────────────────────────────────── docs/
def page(title, description, body, rel_root="", canonical_path=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{esc(PAGES_URL + canonical_path)}">
<meta property="og:image" content="{PAGES_URL}assets/social-card.png">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="Open Career Roadmaps: 175 careers, 1,026 phases, CC BY 4.0">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d0b09">
<link rel="icon" href="{rel_root}assets/mark.png">
<link rel="stylesheet" href="{rel_root}assets/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to the roadmaps</a>
<header class="top">
  <div class="wrap top-row">
    <a class="brand" href="{rel_root}index.html"><img src="{rel_root}assets/mark.png" alt="" width="24" height="25"><span>Open Career Roadmaps</span></a>
    <nav class="nav" aria-label="Site">
      <a class="nav-cats" href="{rel_root}index.html#categories">Categories</a>
      <a href="{rel_root}embed.html">Embed</a>
      <a href="{REPO_URL}">GitHub</a>
      <a class="nav-cta" href="{HOME_PAGES}">Road Mates ↗</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-grid">
    <div>
      <p class="foot-brand">Built by <a href="{HOME_PAGES}">Road Mates</a></p>
      <p class="muted">Type who you want to become and get a phase-by-phase roadmap to get there. Walk it with a coach and people on the same road. Free to start.</p>
    </div>
    <div>
      <p class="muted">Roadmaps are open content under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>: reuse them anywhere, crediting <a href="{SITE}">Road Mates</a> with a link. Code under MIT. <a href="{REPO_URL}">Contribute on GitHub</a>.</p>
    </div>
  </div>
</footer>
<script src="{rel_root}assets/site.js" defer></script>
</body>
</html>
"""


def copy_box(label, code, id_):
    return f"""<div class="copy">
  <div class="copy-head"><span>{esc(label)}</span><button type="button" class="copy-btn" data-copy="{id_}">Copy</button></div>
  <pre><code id="{id_}">{esc(code)}</code></pre>
</div>"""


def resource_count(road):
    return sum(len(p["resources"]) for p in road["phases"]) + len(road["road_resources"])


def road_card(r):
    pages = lambda u: with_utm(u, UTM_PAGES)  # noqa: E731
    guide = f'<a href="{esc(pages(r["guide_url"]))}">How to become ↗</a>' if r["guide_url"] else ""
    return f"""<article class="card road" id="{r['slug']}">
  <h2><a href="{esc(pages(r['url']))}">{esc(r['title'])}</a></h2>
  <p class="summary">{esc(r['summary'])}</p>
  <p class="meta"><span>{len(r['phases'])} phases</span>{'<span>Guide</span>' if r['guide_url'] else ''}{f"<span>{resource_count(r)} resources</span>" if resource_count(r) else ''}</p>
  <p class="actions"><a class="primary" href="{esc(pages(r['url']))}">Full roadmap ↗</a>{guide}<a href="embed.html#{r['slug']}">Embed</a><a href="{REPO_URL}/blob/main/roads/{r['slug']}.md">GitHub</a></p>
</article>"""


def docs_pages(data):
    roads, cats = data["roads"], data["categories"]
    n_phases = sum(len(r["phases"]) for r in roads)
    by_cat = {c["slug"]: [r for r in roads if r["category"] == c["slug"]] for c in cats}
    pages_out = {}

    cat_cards = "\n".join(
        f"""<a class="card cat" href="{c['slug']}.html">
  <span class="cat-count">{c['roads']} roadmaps</span>
  <span class="cat-name">{esc(c['label'])}</span>
  <span class="cat-sample">{esc(' · '.join(r['title'] for r in by_cat[c['slug']][:3]))}</span>
</a>""" for c in cats)
    index_lists = "\n".join(
        f"""<section class="idx" aria-labelledby="idx-{c['slug']}">
  <h3 id="idx-{c['slug']}"><a href="{c['slug']}.html">{esc(c['label'])}</a></h3>
  <ul>
{chr(10).join(f'    <li><a href="{esc(with_utm(r["url"], UTM_PAGES))}">{esc(r["title"])}</a> <span>{len(r["phases"])}</span></li>' for r in by_cat[c['slug']])}
  </ul>
</section>""" for c in cats)
    landing = f"""<section class="hero">
  <div class="wrap">
    <p class="eyebrow">Open data · CC BY 4.0</p>
    <h1>Career roadmaps that tell you when you're done.</h1>
    <p class="lead">{len(roads)} careers, phase by phase: what you do in each phase, how long it typically takes, and the proof that shows it's done. Free to read, reuse and embed.</p>
    <p class="hero-actions"><a class="btn" href="#categories">Browse {len(cats)} categories</a><a class="btn ghost" href="embed.html">Put a roadmap on your site</a></p>
    <dl class="stats"><div><dt>Roadmaps</dt><dd>{len(roads)}</dd></div><div><dt>Phases</dt><dd>{n_phases:,}</dd></div><div><dt>Categories</dt><dd>{len(cats)}</dd></div></dl>
  </div>
</section>
<section class="wrap block" id="categories" aria-labelledby="categories-h">
  <h2 id="categories-h" class="section-h">Categories</h2>
  <div class="grid cats">
{cat_cards}
  </div>
</section>
<section class="wrap block" aria-labelledby="all-h">
  <h2 id="all-h" class="section-h">Every roadmap</h2>
  <p class="muted">Each links to the full roadmap on Road Mates. The number is its phases.</p>
  <div class="idx-grid">
{index_lists}
  </div>
</section>
<section class="wrap block" aria-labelledby="reuse-h">
  <h2 id="reuse-h" class="section-h">Reuse them</h2>
  <p>Every roadmap is open content under CC BY 4.0. Quote it, translate it, teach from it, build on it. Credit Road Mates with a link, like this:</p>
  {copy_box("Attribution (HTML)", attribution_html(), "attr")}
  <p class="muted">The data is one JSON file with a schema: <a href="{REPO_URL}/blob/main/data/roads.json">data/roads.json</a>.</p>
</section>"""
    pages_out["index.html"] = page(
        "Open Career Roadmaps: phase-by-phase roadmaps for " + str(len(roads)) + " careers",
        f"Open, phase-by-phase roadmaps for {len(roads)} careers: what you do in each phase, how long it takes, and the proof that it's done. CC BY 4.0, by Road Mates.",
        landing,
    )

    def cat_nav(current):
        current_attr = ' aria-current="page"'
        return "\n".join(f'<a href="{c["slug"]}.html"{current_attr if c["slug"] == current else ""}>{esc(c["label"])}</a>'
                         for c in cats)
    for c in cats:
        rs = by_cat[c["slug"]]
        body = f"""<section class="wrap block">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">All roadmaps</a> <span aria-hidden="true">/</span> <span>{esc(c['label'])}</span></nav>
  <h1 class="page-h">{esc(c['label'])} career roadmaps</h1>
  <p class="lead">{len(rs)} roadmaps. Every phase has its typical duration and the proof that shows it's done.</p>
  <div class="grid roads">
{chr(10).join(road_card(r) for r in rs)}
  </div>
  <nav class="pills" aria-label="Categories">
{cat_nav(c['slug'])}
  </nav>
</section>"""
        pages_out[f"{c['slug']}.html"] = page(
            f"{c['label']} career roadmaps · Open Career Roadmaps",
            f"{len(rs)} phase-by-phase {c['label']} career roadmaps: {', '.join(r['title'] for r in rs[:6])} and more. By Road Mates.",
            body, canonical_path=f"{c['slug']}.html",
        )

    options = "\n".join(
        f'<optgroup label="{esc(c["label"])}">' + "".join(f'<option value="{r["slug"]}">{esc(r["title"])}</option>' for r in by_cat[c["slug"]]) + "</optgroup>"
        for c in cats)
    first = roads[0]
    embed = f"""<section class="wrap block">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">All roadmaps</a> <span aria-hidden="true">/</span> <span>Embed</span></nav>
  <h1 class="page-h">Put a career roadmap on your site</h1>
  <p class="lead">Writing about a career? Paste its roadmap into your post. The embed stays up to date as the roadmap improves, costs your page no script, and carries a credit link to Road Mates.</p>
  <div class="embed-grid">
    <div>
      <label class="field" for="road">Roadmap</label>
      <select id="road" class="select">
{options}
      </select>
      {copy_box("Embed (iframe)", embed_iframe(first), "snip-iframe")}
      {copy_box("Link card (no iframe: Medium, Substack, site builders)", embed_card(first), "snip-card")}
      <p class="muted">Credit line for quoting a roadmap's text instead (CC BY 4.0):</p>
      {copy_box("Attribution (HTML)", attribution_html(first), "snip-attr")}
      <noscript><p class="muted">Each roadmap's embed code is also on its page on <a href="{REPO_URL}/tree/main/roads">GitHub</a>.</p></noscript>
    </div>
    <div>
      <p class="field">Preview</p>
      <iframe id="preview" class="preview" src="{esc(first['embed_url'])}" title="Roadmap preview" loading="lazy"></iframe>
    </div>
  </div>
</section>"""
    pages_out["embed.html"] = page(
        "Embed a career roadmap · Open Career Roadmaps",
        f"Free embed code for {len(roads)} phase-by-phase career roadmaps by Road Mates: an iframe or a plain link card for any blog or site.",
        embed + '\n<script src="assets/embed.js" defer></script>', canonical_path="embed.html",
    )

    embeds = {r["slug"]: {"iframe": embed_iframe(r), "card": embed_card(r), "attribution": attribution_html(r)} for r in roads}
    pages_out["assets/embeds.json"] = json.dumps(embeds, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n"
    return pages_out


# ───────────────────────────────────────────────────────────────── plan + apply
def plan(data):
    """Every file the render owns -> its desired content (None = delete)."""
    labels = {c["slug"]: c["label"] for c in data["categories"]}
    out = {}
    slugs = set()
    for r in data["roads"]:
        slugs.add(r["slug"])
        path = ROADS_DIR / f"{r['slug']}.md"
        existing = path.read_text(encoding="utf-8") if path.exists() else None
        out[path] = render_road_file(r, labels[r["category"]], existing)
    for path in sorted(ROADS_DIR.glob("*.md")):
        if path.stem not in slugs and path.name != "README.md":
            text = path.read_text(encoding="utf-8")
            if has_contributions(text):
                raise RenderError(f"roads/{path.name}: this road is gone from roadmates.co but its Sticking points hold "
                                  "contributions. Move them to the road it became (or delete them), then run again.")
            out[path] = None
    if not README.exists():
        raise RenderError("README.md is missing")
    out[README] = replace_blocks(README.read_text(encoding="utf-8"), readme_blocks(data), "README.md")
    owned = {DOCS / name: text for name, text in docs_pages(data).items()}
    for path in sorted(DOCS.glob("*.html")):
        if path not in owned:
            out[path] = None
    out.update(owned)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if any generated file is out of date; write nothing")
    args = ap.parse_args(argv)
    if not DATA.exists():
        print("no data/roads.json: run scripts/export.py first")
        return 1
    data = json.loads(DATA.read_text(encoding="utf-8"))
    try:
        files = plan(data)
    except RenderError as e:
        print(f"render failed: {e}")
        return 1
    stale = []
    for path, text in files.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == text:
            continue
        stale.append(path.relative_to(ROOT).as_posix())
        if args.check:
            continue
        if text is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    if args.check:
        if stale:
            print("out of date (run python3 scripts/render.py):\n" + "\n".join(f"  {s}" for s in stale[:40]))
            return 1
        print(f"{len(files)} generated files in sync with data/roads.json")
        return 0
    print(f"rendered {len(files)} files, {len(stale)} changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
