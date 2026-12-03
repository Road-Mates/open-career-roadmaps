# Plan: open-roadmaps (the public content repo, first cut)

Goal: a repo of open career roadmaps that earns stars, citations and followed backlinks for roadmates.co,
without outranking roadmates.co with its own text.

## Decisions
- Source = production Supabase read as a signed-out visitor (PostgREST + anon key from env). Read-only by
  construction: the script only issues GET, refuses a service-role/secret key, and sees exactly what the public site
  sees (RLS `using (true)` tables).
- "Public on roadmates.co" = every `goal_templates` row (the All roadmaps page lists them all via `roads_directory`),
  only while the production `road` switch is ON (the road pages 404 otherwise; the export aborts).
- Feature flags: phases, durations, proofs and the road's official resources are part of the road page (no switch
  but `road`). Nothing from switched-off features (oracle, resources board, walls_doors, feed...) is exported.
- Free resources = official resources the road page shows (first 4 per phase by created_at), http(s) only, excluding
  `book` (usually paid) and `person`/`other` (not an openable resource). Up to 3 per road: the first eligible one of
  each phase in order, deduped by URL.
- Summary = generated from the phases (count, first and last phase), never the guide text. Guide is linked only.
- Generated blocks are fenced with `<!-- BEGIN GENERATED:<name> -->` markers; everything outside (the Sticking
  points section, README prose) is hand-written and survives weekly exports.
- A road that disappears upstream: its file is deleted if its Sticking points are empty; if it has community
  content the render fails and names it, so a maintainer moves the content (never silently lost).
- Links: repo Markdown uses `utm_source=github`, the Pages site `utm_source=github-pages`, both with
  `utm_medium=referral&utm_campaign=open-roadmaps`. Snippets other sites paste (embed, attribution) use the clean
  canonical URL.
- No sitemap/robots/indexing files on the Pages site (his order).

## Steps
1. Schema + export + render + tests.
2. Run the export (read-only) and commit data + generated files.
3. README, CONTRIBUTING, LICENSE (CC BY 4.0), LICENSE-CODE (MIT), issue forms, PR template.
4. docs/ site: landing, 12 category pages, embed page.
5. verify.sh green; hands-on: README rendered (GitHub markdown API) + docs site served locally, desktop + mobile screenshots.
