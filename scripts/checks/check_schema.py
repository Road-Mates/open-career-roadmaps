"""data/roads.json must validate against data/roads.schema.json, and slugs must be unique and sorted."""

import json
import sys

from _files import ROOT

DATA = ROOT / "data" / "roads.json"
SCHEMA = ROOT / "data" / "roads.schema.json"


def main():
    if not DATA.exists() and not SCHEMA.exists():
        print("no data/roads.json yet: nothing to validate")
        return 0
    if not DATA.exists() or not SCHEMA.exists():
        print("data/roads.json and data/roads.schema.json must exist together")
        return 1
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        print("jsonschema is not installed: pip install -r requirements-dev.txt")
        return 1
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    data = json.loads(DATA.read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.absolute_path))
    for e in errors[:50]:
        print(f"  {'/'.join(str(p) for p in e.absolute_path) or '(root)'}: {e.message}")
    if errors:
        print(f"{len(errors)} schema error(s) in data/roads.json")
        return 1
    slugs = [r["slug"] for r in data["roads"]]
    if len(slugs) != len(set(slugs)):
        print("duplicate slugs in data/roads.json")
        return 1
    order = {c["slug"]: i for i, c in enumerate(data["categories"])}
    unknown = sorted({r["category"] for r in data["roads"]} - set(order))
    if unknown:
        print(f"roads use categories missing from the categories list: {unknown}")
        return 1
    counts = {}
    for r in data["roads"]:
        counts[r["category"]] = counts.get(r["category"], 0) + 1
    wrong = [c["slug"] for c in data["categories"] if counts.get(c["slug"], 0) != c["roads"]]
    if wrong:
        print(f"category road counts do not match the roads: {wrong}")
        return 1
    key = [(order[r["category"]], r["title"].lower(), r["slug"]) for r in data["roads"]]
    if key != sorted(key):
        print("data/roads.json is not in its deterministic order (category order, title, slug)")
        return 1
    print(f"data/roads.json valid: {len(slugs)} roads")
    return 0


if __name__ == "__main__":
    sys.exit(main())
