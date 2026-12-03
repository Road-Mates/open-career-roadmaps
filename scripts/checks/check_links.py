"""Offline link checks (no network, so it never crawls roadmates.co):

1. Every roadmates.co road link in the repo points at a real road slug (one in data/roads.json).
2. Every relative link in Markdown and in docs/*.html points at a file that exists.
3. Every link to this repo or its Pages site uses its real owner and name.


Catches typos, hand-edited links and roads that were renamed or retired upstream. Paths under a road
(/roadmaps/<slug>/embed, /roadmaps/<slug>/how-to-become, ...) are checked by their road slug.
"""

import json
import re
import sys

from _files import ROOT, read_text, tracked_files

DATA = ROOT / "data" / "roads.json"
LINK = re.compile(r"roadmates\.co/roadmaps/([A-Za-z0-9_\-%.]+)")
# Pages under /roadmaps that are not roads.
NOT_ROADS = set()
SKIP = {"scripts/checks/check_links.py"}


MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
HTML_LINK = re.compile(r'(?:href|src)="([^"]+)"')
OWN = re.compile(r"https://(?:github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)|([a-z0-9-]+)\.github\.io/([a-z0-9_.-]+))")
OWNER, REPO = "road-mates", "open-career-roadmaps"


def local_target(rel, href):
    """The file a relative link points at, or None for an absolute/anchor-only/mail link."""
    if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I) or href.startswith(("#", "//")) or "{" in href:
        return None
    path = href.split("#", 1)[0].split("?", 1)[0]
    if not path:
        return None
    return (ROOT / rel).parent / path


def other_checks():
    bad = []
    for rel, path in tracked_files():
        if rel in SKIP or rel.startswith(("tests/", "work/")):
            continue
        text = read_text(path)
        if text is None:
            continue
        links = []
        if rel.endswith(".md"):
            links = MD_LINK.findall(text)
        elif rel.startswith("docs/") and rel.endswith(".html"):
            links = HTML_LINK.findall(text)
        for href in links:
            target = local_target(rel, href)
            if target is not None and not target.exists():
                bad.append(f"  {rel}: relative link {href} points at nothing")
        for m in OWN.finditer(text):
            owner, repo = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            if repo == REPO and owner.lower() != OWNER:
                bad.append(f"  {rel}: {m.group(0)} uses the wrong owner (want {OWNER})")
            elif owner.lower() == OWNER and repo != REPO:
                bad.append(f"  {rel}: {m.group(0)} is not {OWNER}/{REPO}")
    return bad


def main():
    slugs = set()
    if DATA.exists():
        slugs = {r["slug"] for r in json.loads(DATA.read_text(encoding="utf-8"))["roads"]}
    bad = []
    checked = 0
    for rel, path in tracked_files():
        if rel in SKIP or rel.startswith("tests/"):
            continue
        text = read_text(path)
        if text is None:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in LINK.finditer(line):
                slug = m.group(1).rstrip(".")
                checked += 1
                if slug not in slugs and slug not in NOT_ROADS:
                    bad.append(f"  {rel}:{lineno}: /roadmaps/{slug} is not a road in data/roads.json")
    other = other_checks()
    for b in (bad + other)[:100]:
        print(b)
    if bad or other:
        print(f"{len(bad)} broken roadmates.co road link(s), {len(other)} broken relative/own-repo link(s)")
        return 1
    print(f"{checked} roadmates.co road links, all to real slugs ({len(slugs)} roads known); "
          "relative links and own-repo links all resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main())
