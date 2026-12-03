# Contributing

Thanks for helping. This repo gets better with what only people who walked a road know: where it gets hard.

## What lives where

| Part | Who writes it | How to change it |
|---|---|---|
| A road's **phases, durations, proofs and resources** | Exported weekly from [Road Mates](https://roadmates.co) | [Open a "Fix a phase" issue](https://github.com/road-mates/open-career-roadmaps/issues/new?template=fix-phase.yml). We fix it at the source and the next export brings it here. |
| A road's **Sticking points** | You | Edit the road file and open a pull request. |
| **New careers** | Road Mates, from your suggestion | [Open an "Add a career" issue](https://github.com/road-mates/open-career-roadmaps/issues/new?template=add-career.yml). |
| The README prose, docs, scripts | Anyone | Pull request. |

Everything between `<!-- BEGIN GENERATED:... -->` and `<!-- END GENERATED:... -->` is rewritten by every export.
Edits there are lost, and the checks fail on them. Edit outside those markers.

## Add a sticking point

A sticking point is where people stall on a road, and what got them past it.

1. Open the road's file in [`roads/`](roads/) and click the pencil icon (GitHub forks it for you).
2. Under **Sticking points**, replace the "_None yet._" line (or add below the last point) with one line:

   ```markdown
   - **Phase 3, Implementing Deep Learning Models:** I kept rereading papers without building anything. Reproducing one small paper end to end, badly, is what got me moving.
   ```

3. Open the pull request. One road per pull request, please.

Good sticking points are:

- **Yours.** Something you or someone you coached actually hit. Not general advice.
- **Specific.** Name the phase. Say what blocked you, then what got you past it.
- **Short.** One or two sentences. No links to your own products or courses.

Not sure about the wording? Use the [issue form](https://github.com/road-mates/open-career-roadmaps/issues/new?template=sticking-point.yml)
and we'll add it.

## Before you open a pull request

```bash
pip install -r requirements-dev.txt
./scripts/verify.sh
```

`verify.sh` checks the data against its schema, that every roadmates.co link points at a real road, that no secret is
committed, and that the generated parts match `data/roads.json`. CI runs the same script.

## License of contributions

By contributing you agree that your contribution is licensed under the repository's licenses: **CC BY 4.0** for
content (roads, data, docs) and **MIT** for code (scripts, tests, workflows).

## Be kind

Many people here are at the start of something hard. Be generous with them.
