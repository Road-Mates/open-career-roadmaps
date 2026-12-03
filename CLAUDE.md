# Project instructions

<!-- Keep this file under 200 lines. Facts and rules only, never procedures.
     Procedures belong in .claude/skills/. -->

## What this is

Open Career Roadmaps: a public-content repo of phase-by-phase career roadmaps (title, category, one-line
summary, phases with what you do, typical duration, the "done when" proof, sticking points and every official
resource) exported one way from
the Road Mates production database, plus a static GitHub Pages site in `docs/`. It exists to earn stars,
citations and followed backlinks for roadmates.co while the app repo stays private. Content is CC BY 4.0
(`LICENSE`), code is MIT (`LICENSE-CODE`). Stack: Markdown, JSON (+ JSON Schema), plain HTML/CSS, Python 3
stdlib scripts. No build step, no framework.

Hard rules:
- The export is READ-ONLY against production and reads credentials from the environment at run time only.
  Never commit a secret (verify.sh's `no secrets` step enforces it).
- Only roads public on roadmates.co, and nothing from a feature that is switched off in production `feature_flags`.
- Publish the road data we have, untrimmed (Homayoun, 2026-12-03), but never the full "how to become" guide text:
  link to it.
- Never propose sitemap, indexing, IndexNow or internal-linking work for roadmates.co (Homayoun's order, 2026-12-02).
- `docs/` is the public GitHub Pages site. The kit's project notes (`docs/PRD.md`, `ARCHITECTURE.md`, `DECISIONS.md`,
  `audits/`) also live there but are excluded from the site by `docs/_config.yml`. The repo itself will be public:
  never write anything private in any file.
- The repo is `Road-Mates/open-career-roadmaps`, public, with Pages from `main:/docs`. Hands-on evidence is never
  committed (`work/*/evidence/` is gitignored); it lives in `~/Projects/open-career-roadmaps-evidence/`.

## Commands

| Task | Command |
|---|---|
| Verify everything | `./scripts/verify.sh` |
| Verify fast (skip build) | `./scripts/verify.sh --fast` |
| Where are we | `.claude/hooks/state.sh` |
| Merge a PR (the only way) | `./scripts/merge.sh` |
| Tag after a merge (on `main`) | `./scripts/tag-release.sh` |
| Unattended build, survives usage limits | `./scripts/ship-loop.sh` |
| Install the check dependency | `pip install -r requirements-dev.txt` |
| Unit tests | `python3 -m unittest discover -s tests -t . -q` |
| Schema / links / secrets checks | `python3 scripts/checks/check_schema.py` (and `check_links.py`, `check_secrets.py`) |
| Export from prod (read-only, anon key in env) | `python3 scripts/export.py` (`--dry-run` writes nothing) |
| Re-render README / roads / docs from data | `python3 scripts/render.py` (`--check` in verify) |
| Preview the site | `python3 -m http.server -d docs 8765` |

## The verify contract

**Work is not done until `./scripts/verify.sh` exits 0.**

Never report a feature complete on a failing or unrun verify. CI runs this exact
script — not a copy of its steps — so local green means CI green.

**Never write a completion criterion that has no exit code.** If a claim cannot fail
mechanically, it will eventually be reported as passed without being true.

## Definition of done

A feature is done when all of these hold:

1. `./scripts/verify.sh` exits 0
2. Every acceptance criterion in `work/<slug>/spec.md` (or `plan.md` when there is
   no spec) is ticked, each with the command output that proves it
3. The `spec-auditor` subagent returns PASS — at most two rounds; anything fixed
   after round 2 is listed in the PR body
4. Someone used it: the change was run the way a user would, and the proof is in
   `work/<slug>/evidence/` — screenshots for anything with a screen, a saved terminal
   transcript for CLIs, APIs and libraries — with `CHECKED.md` naming the commit tested
5. CI is green on the PR
6. Merged with `./scripts/merge.sh`, which refuses without 1, 4 and 5. `gh pr merge`
   is blocked by a hook. **Never merge blind.**

## Scale the ceremony to the change

| Change | Path |
|---|---|
| < ~50 lines, one file, obvious | branch → implement → verify → hands-on check → PR → `./scripts/merge.sh`. Skip spec and plan. |
| Multi-file, one sitting | plan in `work/<slug>/plan.md`, then implement. Skip spec. |
| New surface, ambiguous, or > one sitting | full loop: spec → plan → implement |

Unskippable ceremony gets abandoned. Match the process to the size of the work.

## Build vertically, never horizontally

Every issue must cross the whole stack and end in something a user can do.

- Good: "User can sign up" — schema + server + UI + tests, all in one issue.
- Bad: "Set up the database", then "build the API", then "build the UI".

A horizontal slice cannot be demoed, cannot be verified end to end, and cannot be
merged safely on its own.

## Git rules

- **Never commit to `main`.** Every change goes on `<type>/<slug>` and lands via PR.
- The branch name always matches its `work/<slug>/` folder.
- One commit per plan step. Each commit leaves verify green so `git bisect` works.
- Conventional prefixes: `feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`.
- Squash on merge (unless the repo turns squash off in GitHub, then a merge commit). Delete the branch.
- Never force-push a shared branch.
- Versions are git tags (SemVer), cut by `./scripts/tag-release.sh` on `main` after each
  merge: `feat` → minor, `fix`/`perf` → patch. Never tag by hand, never edit a tag.

## Safety

- **Never deploy.** Deploying is a human action, or CI on merge to `main`.
- Never read or write `.env*`, `*.pem`, or anything under `secrets/`.
- Never pipe a remote script into a shell.
- Run at most 3 subagents at once. Do not let a subagent spawn its own subagents.

## Project state lives on disk

| File | Holds |
|---|---|
| `docs/PRD.md` | What we are building and why. Scope and non-goals. |
| `docs/ARCHITECTURE.md` | Stack, layout, boundaries, and the reasoning behind them. |
| `docs/DECISIONS.md` | Append-only. One line per decision, newest last. |
| `docs/audits/` | Milestone security and performance reports. |
| `work/BOARD.md` | Slices, milestones, status. The only list of what is left. |
| `work/<slug>/spec.md` | Problem, acceptance criteria as checkboxes, out of scope. |
| `work/<slug>/plan.md` | `Now:` line, then numbered steps, exact files, how each is verified. |
| `work/<slug>/audit.md` | The independent review, stamped with the commit it audited. |
| `work/<slug>/evidence/` | Screenshots / transcripts of the hands-on check, plus `CHECKED.md`. |
| `work/<slug>/notes.md` | Anything learned the hard way. Environment traps especially. |
| `work/.shipping` | Exists while `/ship-it` runs. The Stop hook keeps the loop alive. |
| `work/BLOCKED.md` | Exists only when waiting on the user. Stops the loop. |

Read `docs/` before planning. Append to `DECISIONS.md` on merge. `work/<slug>/` is
deleted after merge — git history is the archive.

## Resuming after an interruption

Never resume from memory. Run `git branch --show-current`, `git log --oneline -15`,
and read `work/<slug>/plan.md`. Resume from the last verified state.

This also applies after a usage-limit pause and after context compaction. The
SessionStart hook prints the current state into context each time. When it disagrees
with what you remember, the disk is right. A review report whose `AUDITED:` commit
equals HEAD has already run — reuse it.
