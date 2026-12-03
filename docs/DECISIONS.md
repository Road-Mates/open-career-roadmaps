# Decisions

Append-only. One line per decision, newest last. (Excluded from the Pages site by docs/_config.yml.)

- 2026-12-03: Source is the production DB read as a signed-out visitor (PostgREST + public anon key): read-only by construction; the export refuses keys that could write and sends only GET.
- 2026-12-03: "Public road" = every goal_templates row with phases, exported only while the production `road` switch is ON. Official phase resources are part of the road page (not the switched-off Resources feature).
- 2026-12-03: Free resources = the official ones the road page shows (first 4 per phase), excluding books, people and "other"; up to 3 per road, spread across phases.
- 2026-12-03: The one-line summary is generated from the phases, never the guide text. Guides are linked, not copied.
- 2026-12-03: Generated blocks are fenced by markers so community Sticking points survive weekly exports; a retired road with contributions fails the render instead of losing them.
- 2026-12-03: UTM: repo Markdown utm_source=github, Pages site utm_source=github-pages; third-party snippets (embed, attribution) use the clean canonical road URL.
- 2026-12-03: LICENSE is the verbatim CC BY 4.0 text (so GitHub detects it); the request to credit with a followed link to roadmates.co lives in ATTRIBUTION.md, as CC BY 4.0 §3(a)(1)(A)(i) allows.
- 2026-12-03: The Pages site is one landing page, one page per category and an embed page. No per-road pages, no sitemap/robots files.
- 2026-12-03: Homayoun: publish the road data untrimmed. Every official resource per phase (in the site's order, with type and note), every phase's description and stored sticking points. Community resources stay out (the Resources feature is off). The guide text stays out (link only).
- 2026-12-03: The repo moved to Road-Mates/open-career-roadmaps and goes public. Hands-on evidence is not committed: work/*/evidence/ is gitignored, kept in ~/Projects/open-career-roadmaps-evidence/.
