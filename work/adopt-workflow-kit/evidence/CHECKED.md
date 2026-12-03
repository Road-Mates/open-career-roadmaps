# Hands-on check: kit adoption

CHECKED: 037e0914a0df0cf217d5c15857ca7bb82f9bdc71

What I did: ran `./scripts/verify.sh` and `./scripts/check-config.sh` the way CI and the merge gate run them, then
planted one failure for each check (a JWT-shaped key, env files, a force-added `.pem`, a link to a road slug that
does not exist, an invalid `data/roads.json`), ran the check, and cleaned up.

What I saw (full transcript in `verify-transcript.txt`):
- verify.sh: VERIFY PASSED (python syntax, unit tests, json schema, road links, no secrets).
- Every planted failure made its check exit 1 with a file:line message; cleanup brought VERIFY PASSED back.
- Found and fixed during the check: `.env.production` was not git-ignored (only `.env` and `.env*.local` were).
  `.gitignore` now ignores every `.env.*` except `.env.example`.

This PR has no screen. The README and docs/ screenshots belong to the content PR that follows.
