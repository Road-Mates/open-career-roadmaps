"""Every roadmates.co road link in the repo must point at a real road slug (one in data/roads.json).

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
    for b in bad[:100]:
        print(b)
    if bad:
        print(f"{len(bad)} broken roadmates.co road link(s)")
        return 1
    print(f"{checked} roadmates.co road links, all to real slugs ({len(slugs)} roads known)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
