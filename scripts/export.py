#!/usr/bin/env python3
"""One-way export: Road Mates production database -> data/roads.json (then scripts/render.py writes the rest).

READ-ONLY by construction:
  * it reads as a signed-out visitor: PostgREST with the PUBLIC anon (or publishable) key, the same key every
    roadmates.co visitor's browser already holds, so it sees exactly what the public road pages show;
  * it refuses a service-role JWT or an `sb_secret_` key outright;
  * it only ever sends GET requests.
Credentials come from the environment at run time only and are never written anywhere:
  SUPABASE_URL       (or NEXT_PUBLIC_SUPABASE_URL)
  SUPABASE_ANON_KEY  (or NEXT_PUBLIC_SUPABASE_ANON_KEY)

Idempotent and deterministic: no timestamps in the output, a fixed sort everywhere, so a weekly run on unchanged
data produces no diff at all.

  python3 scripts/export.py            export, then render README / roads/*.md / docs/
  python3 scripts/export.py --dry-run  fetch and print a summary, write nothing
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roadlib import (  # noqa: E402
    CATEGORIES, FREE_TYPES, RESOURCES_SHOWN_PER_PHASE, SITE, category_order, display_name, slugify, summary,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "roads.json"
PAGE = 1000  # PostgREST's max rows per response


class ExportError(Exception):
    pass


def credentials():
    url = os.environ.get("SUPABASE_URL") or os.environ.get("NEXT_PUBLIC_SUPABASE_URL")
    key = os.environ.get("SUPABASE_ANON_KEY") or os.environ.get("NEXT_PUBLIC_SUPABASE_ANON_KEY")
    if not url or not key:
        raise ExportError("set SUPABASE_URL and SUPABASE_ANON_KEY (the public anon key) in the environment")
    if not url.startswith("https://"):
        raise ExportError("SUPABASE_URL must be an https:// URL")
    assert_public_key(key)
    return url.rstrip("/"), key


def assert_public_key(key):
    """Only the public key a signed-out visitor uses. A service-role or secret key could write: refuse it."""
    if key.startswith("sb_secret_"):
        raise ExportError("refusing a secret key: the export reads with the public anon/publishable key only")
    if key.startswith("sb_publishable_"):
        return
    parts = key.split(".")
    if len(parts) != 3:
        raise ExportError("SUPABASE_ANON_KEY is neither a JWT nor an sb_publishable_ key")
    try:
        payload = json.loads(base64.urlsafe_b64decode(parts[1] + "=" * (-len(parts[1]) % 4)))
    except ValueError as e:
        raise ExportError("SUPABASE_ANON_KEY is not a readable JWT") from e
    if payload.get("role") != "anon":
        raise ExportError(f"refusing a '{payload.get('role')}' key: the export reads with the anon key only")


class Reader:
    """GET-only PostgREST reader with pagination."""

    def __init__(self, url, key):
        self.base = f"{url}/rest/v1/"
        self.headers = {"apikey": key, "Authorization": f"Bearer {key}", "Accept": "application/json"}

    def get(self, table, params):
        rows, offset = [], 0
        while True:
            query = urllib.parse.urlencode({**params, "limit": PAGE, "offset": offset})
            req = urllib.request.Request(f"{self.base}{table}?{query}", headers=self.headers, method="GET")
            try:
                with urllib.request.urlopen(req, timeout=60) as res:
                    page = json.load(res)
            except urllib.error.HTTPError as e:
                raise ExportError(f"reading {table} failed: HTTP {e.code}") from None
            except urllib.error.URLError as e:
                raise ExportError(f"reading {table} failed: {e.reason}") from None
            rows.extend(page)
            if len(page) < PAGE:
                return rows
            offset += PAGE


def safe_href(url):
    try:
        parsed = urllib.parse.urlsplit(url.strip())
    except ValueError:
        return None
    return url.strip() if parsed.scheme in ("http", "https") and parsed.netloc else None


def pick_resources(phases, resources_by_phase):
    """Up to 3 free resources: the first eligible one of each phase, in phase order, then a second round, deduped."""
    shown = [resources_by_phase.get(p["id"], [])[:RESOURCES_SHOWN_PER_PHASE] for p in phases]
    eligible = [
        [r for r in rs if (r.get("resource_type") in FREE_TYPES) and safe_href(r.get("url") or "") and r.get("title")]
        for rs in shown
    ]
    picked, seen = [], set()
    depth = max((len(e) for e in eligible), default=0)
    for round_ in range(depth):
        for position, rs in enumerate(eligible, 1):
            if len(picked) == 3:
                return picked
            if round_ < len(rs):
                r = rs[round_]
                href = safe_href(r["url"])
                key = href.rstrip("/").lower()
                if key in seen:
                    continue
                seen.add(key)
                picked.append({"title": r["title"].strip(), "url": href, "type": r.get("resource_type"), "phase": position})
    return picked


def build(reader):
    flags = reader.get("feature_flags", {"select": "key,enabled", "environment": "eq.production", "order": "key"})
    state = {f["key"]: f["enabled"] for f in flags}
    if state.get("road") is not True:
        raise ExportError("the production 'road' switch is OFF (or unreadable): road pages are not public, nothing to export")

    templates = reader.get("goal_templates", {"select": "id,canonical_name,slug,category", "order": "id"})
    phases = reader.get(
        "template_phases",
        {"select": "id,template_id,name,typical_duration,proof_needed,order_index", "order": "template_id,order_index,id"},
    )
    resources = reader.get(
        "phase_resources",
        {
            "select": "id,template_phase_id,title,url,resource_type,created_at",
            "source": "eq.official",
            "template_phase_id": "not.is.null",
            "order": "template_phase_id,created_at,id",
        },
    )
    guides = {r["template_id"] for r in reader.get("road_articles", {"select": "template_id", "order": "template_id"})}

    phases_by_road, resources_by_phase = {}, {}
    for p in phases:
        phases_by_road.setdefault(p["template_id"], []).append(p)
    for r in resources:
        resources_by_phase.setdefault(r["template_phase_id"], []).append(r)
    for rs in resources_by_phase.values():  # the road page's order (oldest first); sorted here too, not only by the DB
        rs.sort(key=lambda r: (r.get("created_at") or "", r["id"]))

    known = {c["slug"] for c in CATEGORIES}
    roads = []
    for t in templates:
        slug = t.get("slug") or slugify(t["canonical_name"])
        road_phases = sorted(phases_by_road.get(t["id"], []), key=lambda p: (p["order_index"], p["id"]))
        if not road_phases or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            continue  # a road with no phases has nothing to show
        category = t.get("category") if t.get("category") in known else "more"
        title = display_name(t["canonical_name"])
        url = f"{SITE}/roadmaps/{slug}"
        roads.append({
            "slug": slug,
            "title": title,
            "category": category,
            "summary": summary(title, [p["name"] for p in road_phases]),
            "url": url,
            "guide_url": f"{url}/how-to-become" if t["id"] in guides else None,
            "embed_url": f"{url}/embed",
            "phases": [
                {
                    "position": i,
                    "name": display_name(p["name"]),
                    "duration": (p.get("typical_duration") or "").strip() or None,
                    "done_when": (p.get("proof_needed") or "").strip() or None,
                    "url": f"{url}/{slugify(p['name'])}",
                }
                for i, p in enumerate(road_phases, 1)
            ],
            "resources": pick_resources(road_phases, resources_by_phase),
        })

    if not roads:
        raise ExportError("the export found no roads: refusing to write an empty catalogue")
    roads.sort(key=lambda r: (category_order(r["category"]), r["title"].lower(), r["slug"]))
    counts = {}
    for r in roads:
        counts[r["category"]] = counts.get(r["category"], 0) + 1
    categories = [{"slug": c["slug"], "label": c["label"], "roads": counts[c["slug"]]} for c in CATEGORIES if c["slug"] in counts]
    return {
        "$schema": "./roads.schema.json",
        "name": "Open Career Roadmaps",
        "license": "CC-BY-4.0",
        "attribution": {"text": "Road Mates", "url": SITE},
        "source": f"{SITE}/roadmaps",
        "categories": categories,
        "roads": roads,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="fetch and summarise, write nothing")
    ap.add_argument("--no-render", action="store_true", help="write data/roads.json only")
    args = ap.parse_args(argv)
    try:
        data = build(Reader(*credentials()))
    except ExportError as e:
        print(f"export failed: {e}", file=sys.stderr)
        return 1
    n_res = sum(len(r["resources"]) for r in data["roads"])
    print(f"{len(data['roads'])} roads in {len(data['categories'])} categories, "
          f"{sum(len(r['phases']) for r in data['roads'])} phases, {n_res} resources, "
          f"{sum(1 for r in data['roads'] if r['guide_url'])} with a guide")
    if args.dry_run:
        return 0
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists() and OUT.read_text(encoding="utf-8") == text:
        print("data/roads.json unchanged")
    else:
        OUT.write_text(text, encoding="utf-8")
        print("wrote data/roads.json")
    if args.no_render:
        return 0
    sys.stdout.flush()
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "render.py")], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
