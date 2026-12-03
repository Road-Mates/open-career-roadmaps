#!/usr/bin/env bash
# The single definition of "done".
#
# The agent runs this. The pre-merge gate runs this. CI runs THIS FILE, never a
# copy of its steps — that is what stops local green and CI green from drifting
# apart. Add a check here and all three consumers get it at once.
#
#   ./scripts/verify.sh          full run
#   ./scripts/verify.sh --fast   same checks (this repo has no slow build step)
#
# Stack: static content (Markdown, JSON, plain HTML in docs/) plus Python 3 stdlib scripts.
# Needs: python3, and `pip install -r requirements-dev.txt` (jsonschema) for the schema check.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

FAILED=()
step() {
  local name=$1; shift
  printf '\n──  %s\n' "$name"
  if "$@"; then
    printf '  ok  %s\n' "$name"
  else
    printf '  FAIL  %s\n' "$name"
    FAILED+=("$name")
  fi
}

command -v python3 >/dev/null 2>&1 || { echo "python3 is required"; exit 1; }

compile_all() { git ls-files -z --cached --others --exclude-standard -- '*.py' | xargs -0 -r python3 -m py_compile; }

step "python syntax" compile_all
step "unit tests"    python3 -m unittest discover -s tests -t . -q
step "json schema"   python3 scripts/checks/check_schema.py
step "road links"    python3 scripts/checks/check_links.py
step "no secrets"    python3 scripts/checks/check_secrets.py
if [ -f scripts/render.py ]; then
  # Generated files (README index, roads/*.md, docs/) must match data/roads.json exactly.
  step "generated files in sync" python3 scripts/render.py --check
fi

echo
if [ ${#FAILED[@]} -gt 0 ]; then
  printf 'VERIFY FAILED: %s\n' "${FAILED[*]}"
  exit 1
fi
echo "VERIFY PASSED"
