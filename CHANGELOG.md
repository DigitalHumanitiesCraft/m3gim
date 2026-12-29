# Changelog

Each version states its number, date and review status. The status follows three values: `built` means agents built the state and the project's executable checks pass, `reviewed` means an independent agent with fresh context found no material finding and the knowledge documents agree with code and data, and `validated` means a named person accepted the state for a named purpose. A status applies to exactly the version it stands beside.

## Unreleased

Status: built, on `main` and published with the site. No version number is assigned and no tag set.

- The dashboard keeps every source row when marks from two panels are combined, and its exports name the row behind each filter (M12, 2026-12-12).
- Works carry the composer of the work index and stage parts carry their work wherever the source binds them.
- Places given with a country or an addition are recognised, and the application reports data problems of a run instead of passing over them.
- The two tests that compared the graph with itself now compare it with the source tables.
- A new Wikidata alignment keeps every approved match and tells works of the same title apart by their composer. The requests identify the project without an e-mail address.
- `scripts/check-before-push.py` runs the checks that have to pass before a push.

Checked: Node unit suite, Python invariants and a fresh pipeline run against the shipped data. Known source defects stay red in the data quality tests. Unchecked: scholarly validation of any view.

Not on `main`: the branches `ui-variant*` hold interface drafts that were not accepted. The branches `0.9.1a`, `0.9.1b` and `0.9.1c` hold three new implementations under construction, started from `0.9.1-basis`.

## Knowledge curation, 2026-11-15

No version. The knowledge base was curated against code, data and the current Promptotyping convention, see [knowledge/journal.md](knowledge/journal.md). The published application is unchanged.

## 0.9-rc.1, 2026-09-09

Status: reviewed for the tagged commit. Three independent agents and the root agent audited the published revision, their findings were corrected (E-303, E-304) and checked again. The project lead accepted the designation as partner-review prerelease (E-305). Scholarly validation of the research tasks T1 to T10 is open.

A one-commit repair of the phone tab list waits on the branch `hotfix-phone-tabs` for the user's decision to publish it.

The site served from `main` since 2026-10-02 also carries the untagged commit `3f75a46`, which keeps the preview badge visible at every width. That commit is built only, and on phones it collapses the tab list, which the unreleased change above repairs.

Tag `v0.9-rc.1` and the [GitHub prerelease](https://github.com/DigitalHumanitiesCraft/m3gim/releases/tag/v0.9-rc.1) hold the release notes, verification scope and open source findings.
