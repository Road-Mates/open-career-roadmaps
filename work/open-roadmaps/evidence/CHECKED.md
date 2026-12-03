# Hands-on check: open career roadmaps

CHECKED: ea4ae778e8a54918e4abe790d9f3d56eb2c31fc0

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
4. **Links.** `verify.sh` checks all 5,895 roadmates.co links against the exported slugs. A live pass got 100/100 200s
   before Vercel's firewall challenged this IP for my parallel burst (cleared after ~15 min). Resource links: 408/500
   answer 200; 3 are real 404s (upstream data). Details: `link-check.txt`.

## What I saw
- README: header, badges, hook and "why", jump links and 12 category tables, use/contribute/licence sections render
  cleanly. On mobile, GitHub's tables scroll sideways, as on any README.
- Road file: summary, phase table with "done when", 3 free resources, links to the road and guide, collapsible embed
  code, and the Sticking points invitation.
- Site: no console errors, no horizontal overflow at 375px on any page, every road links to roadmates.co with no nofollow.

## Found and fixed during the check
- Mobile header: the media query zeroed the horizontal padding (nav touched the screen edge), and the sticky header
  was too tall on a phone. Header is now static on mobile, padded, one nav line; "Categories" is hidden there so
  "Road Mates" isn't clipped.
- Anchor jumps landed under the sticky header: added scroll-margin-top.
- README index: the "roadmates.co ↗" cell wrapped, now "Open ↗"; "1026" now "1,026"; homepage links now `roadmates.co/?utm…`.
- Resource picking relied on the DB's sort order; it now sorts locally too (a determinism test caught it).
- The export printed its summary after the render's output (stdout buffering); it now flushes first.
