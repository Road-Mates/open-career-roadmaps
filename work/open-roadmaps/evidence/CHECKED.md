# Hands-on check: open career roadmaps

CHECKED: 3c1c9fd7d9aa4f81feb14189874587bfe349b7c8

## What I did
1. **Export, the way the weekly job will run it.** A read-only dry run against production as a signed-out visitor,
   then a full run on unchanged data (0 files changed = idempotent), then key-refusal runs (service_role JWT,
   sb_secret_ key, no credentials: each exit 1). Transcript: `export-and-verify.txt`.
2. **README and a road file, as GitHub renders them.** Fetched through the GitHub API (`Accept: application/vnd.github.html`)
   at this branch, wrapped in GitHub's markdown CSS, and opened in headless Chromium at 1280px and 375px, dark and light.
3. **The docs/ site, as a visitor sees it.** Served with `python3 -m http.server -d docs` and opened in headless
   Chromium at 1280px and 375px: landing (hero, categories, full index, attribution box), category pages and the embed page.
   On the embed page: opened `embed.html#registered-nurse` (preselected, live roadmates.co preview), then picked Data
   Scientist (hash, snippets and preview followed).
4. **Embed page edge cases** (\`embed-page-behaviour.txt\`, \`site-embed-load-failure.png\`): a messy hash
   (\`#AI-Engineer%20\`) still selects the road; with \`embeds.json\` missing, the copy boxes say so and their buttons
   are disabled (never another road's code), and the preview still follows the pick.
5. **Links.** `verify.sh` checks all 5,895 roadmates.co links against the exported slugs. A live pass got 100/100 200s
   before Vercel's firewall challenged this IP for my parallel burst (cleared after ~15 min). Resource links: 408/500
   answer 200; 3 are real 404s (upstream data). Details: `link-check.txt`.

## What I saw
- README: header, badges, hook and "why", jump links and 12 category tables, use/contribute/licence sections render
  cleanly. On mobile, GitHub's tables scroll sideways, as on any README.
- Road file: summary, phase table with "done when", 3 free resources, links to the road and guide, collapsible embed
  code, and the Sticking points invitation.
- Site: no console errors, no horizontal overflow at 375px on any page, every road links to roadmates.co with no nofollow.

## Independent review (code-review, medium; CodeRabbit was rate-limited) and what changed
- \`render.py\` reused its quote character inside an f-string expression: a SyntaxError before Python 3.12. Fixed; CI now
  runs 3.9 and 3.12, and verify.sh passes in a local 3.9 venv (in \`export-and-verify.txt\`).
- A road with no stored slug would have got an invented one that 404s: now skipped (roadmates.co finds roads only by it).
- A guide whose stored body the site rejects would have been linked (404): the export now applies the site's shape check.
  All 170 real guides pass it.
- The export could have written a file failing its own schema (e.g. a phase name with no a-z/0-9): it now validates
  before writing, and such a phase links its section on the road page (\`#phase-N\`).
- The embed page could hand out another road's code if \`embeds.json\` failed or hadn't loaded: fixed, see 4.
- "an UK…", "a SEO…": acronyms now take the article of their first letter's name. "Ux Engineer" is now "UX Engineer".

## Found and fixed during the check
- Mobile header: the media query zeroed the horizontal padding (nav touched the screen edge), and the sticky header
  was too tall on a phone. Header is now static on mobile, padded, one nav line; "Categories" is hidden there so
  "Road Mates" isn't clipped.
- Anchor jumps landed under the sticky header: added scroll-margin-top.
- README index: the "roadmates.co ↗" cell wrapped, now "Open ↗"; "1026" now "1,026"; homepage links now `roadmates.co/?utm…`.
- Resource picking relied on the DB's sort order; it now sorts locally too (a determinism test caught it).
- The export printed its summary after the render's output (stdout buffering); it now flushes first.

Screenshots and transcripts were taken at 1ae90d1. The only change after that is `.github/workflows/verify.yml` (Python installed with uv so the 3.9 leg runs); CI at 3c1c9fd: verify (3.9) and verify (3.12) both VERIFY PASSED.
