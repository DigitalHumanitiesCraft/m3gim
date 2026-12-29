---
title: Tests
project:
  name: M³GIM
  repository: https://github.com/DigitalHumanitiesCraft/m3gim
status: complete
language: en
version: 0.9
created: 2026-02-19
updated: 2026-12-29
authors: [Christopher Pollin]
generated-with: Codex
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Vorlage Testing
  version: 0.1
  url: https://dhcraft.org/Promptotyping/promptotyping-document/testing
topics: ["[[Test-Driven Development]]", "[[Data Validation]]"]
related: [architecture, data, journal]
---

# Tests

> Quality assurance of the generated dataset and of the artefacts around it. Two layers, three test modes, a test-driven workflow for model changes.

## Purpose

The suite checks source-to-output preservation, model structure and references, publication freshness, pipeline failure paths and frontend behaviour. It combines source-backed expectations with isolated failure cases and actual browser interactions. Its guarantees extend to the assertions and environments exercised. Historical interpretation and acceptance remain with the researchers.

Every test asserts one non-trivial invariant and can fail. Soft warnings belong in `validate.py`.

## Two layers

E-301 adds source-fidelity checks across original recording, JSON-LD, RDF expansion and frontend projection. `test_70_source_fidelity.py` compares resolvable raw source rows and property-level provenance with the actual index cells and cached Wikidata properties. It checks that source values remain literals after RDF expansion and local roles remain on local mention nodes. Transform unit cases cover missing values, conflicting identities, unapproved authority candidates and malformed composites. Frontend cases cover separate names, explicit work/part bindings and the distinction between document dates, statement dates, ranges and qualifiers. Actual browser downloads complement structural export tests. A passing check of transformation fidelity does not establish that the original cataloguing or authority statement is historically correct.

The suite separates two kinds of statement, because the holdings receive new deliveries and a red run can mean two different things.

Invariants check model, pipeline, serialization and frontend contract, independent of the errors the source currently carries. They run as `pytest tests/ -m "not data_quality and not slow"` and must always be green. Red here means the project broke something.

The data mirror carries the marker `data_quality` and checks source cleanliness and source-to-model coverage, including whether every link reaches a record or an implemented mapping. The marker alone does not classify the cause; an unmapped admitted type can require pipeline/model work. Failure messages name source cells for the cataloguing team. These tests carry no hard-coded exception list and turn green with a clean delivery. Run them with `pytest tests/ -m data_quality`. The holdings verifier separates source resolution from rendered coverage; only its source-resolution check belongs to this layer. Missing rendered records are an implementation failure. Release acceptance must assess the named source findings and their impact as recorded in [plan.md](plan.md).

The contract between the layers is the value list `Typ-Rolle.csv`. A recorded value outside the value list is a data mirror finding. A value that stands in the value list but is missing from the vocabulary is an invariant finding, because then the model lags behind.

`scripts/check-before-push.py` joins what has to pass before a push to `main`: the shipped data against a fresh pipeline run, the Node tests and the invariants without a browser. Browser tests and the data mirror stay separate runs.

## The three test modes and the pass-through policy

Hard tests assert a structural invariant and must be green. They catch crashes and silent data loss as well as referential, namespace and identifier guarantees.

Strict xfail tests are expected to be red. `strict=True` makes the suite break as soon as the test passes, which signals that the marker is to be removed. This mode carries both unimplemented model features and source-fix signals.

Report tests never fail. They print the finding without a side effect and do not mutate the tracked quality snapshot, which `report-quality.py` alone maintains.

The dividing line is the pass-through policy. A structural blocker belongs in a hard or an xfail test and the pipeline has to solve it. A content error in the data belongs in a report or a source-fix signal and is corrected at the source by the cataloguing team, never silently in the pipeline.

Four strict xfail markers stand in the suite, each naming the source finding it waits for. An object row that carries nothing beyond its signature, a folio granularity inconsistency between object and link table, a composer spelling variant in the work index, and impossible calendar dates. Each one turns the source fix into a suite break, which is how the marker gets removed.

## Minimum occurrence and the baseline guard

A test that would also pass on an empty dataset asserts nothing. Every test therefore carries a minimum occurrence, derived at runtime from the source where possible, rather than accepting an empty list.

The regression baselines in `tests/fixtures/baseline_counts.json` compare with a greater-or-equal, so growth is allowed and shrinkage is forbidden. Project leadership decided that the minimum values are pulled to roughly ninety percent of the reached actual after every data update. The buffer of ten percent carries the normal variation of a new export, a loss beyond it strikes. Without the pull, the actual values grow silently away from the minimum values and the guard stops catching even the loss of half a holding. The test stays unchanged, the fixture carries the statement.

## Author rules

- Derive lower bounds at runtime from the source. A fixed number bound to the size of one export turns hard tests red against the previous data state.
- Skip only a genuinely optional or export-specific feature. Required source/publication files and model families must fail clearly when absent.
- An unimplemented feature is a strict xfail, not a hard test.
- Some invariants cannot be computed from the graph without a provenance marker written by the pipeline. The marker is then part of the feature.
- A frontend vocabulary parser used in a coupling test strips comments, otherwise it counts commented-out entries as mapped.
- Use source-backed expected values for model and research semantics. Synthetic inputs cover pure functions and failures absent from the current corpus. Import production code under test; avoid duplicating its algorithm as an oracle.
- An integration test may compare consumers with the common selector, but independent source-backed sets must establish that selector's meaning.
- Browser assertions wait for an observable state and operate visible controls. DOM presence alone does not prove that a plot or control is visible.

## TDD workflow for model changes

1. Formulate the invariant. Which output is supposed to come into being?
2. Write the test with `@pytest.mark.xfail(reason=..., strict=True)`, the reason pointing at the anchor in [data.md](data.md) that has to exist first.
3. Anchor a minimum occurrence so the test cannot pass trivially.
4. Implement in `scripts/transform.py` until the test turns XPASS.
5. Remove the xfail marker, suite green again.

Where a feature scales with the source, the test scales with it too, so a new data state runs without test corrections. The order of work is the spec-first order of [`../CLAUDE.md`](../CLAUDE.md), that is [data.md](data.md), then the vocabulary, then the test, then the pipeline (E-133).

## Anchor records

Beside the aggregate-oriented tests, the provenance module keeps a small dictionary of curated anchor records with their expected source row, document type, title fragment and detail count. Each anchor runs through parametrized tests, so the mapping from source cell to dataset node is readable in the test itself.

Two maintenance rules follow. When the source table is resorted, the anchor test breaks on purpose and the fixture is pulled to the new row by hand, because a dynamic row lookup would undercut the contract. And anchors stay few, chosen to cover the breadth of the model rather than every peculiarity. The current anchors live in the test files, this document does not list them.

## Test groups

The per-file list is the directory itself together with the module docstrings. This table gives the ranges and what they are for.

| Range | Purpose |
|---|---|
| 01 to 19 | The generated dataset against the source. Schema, string hygiene, roundtrip of object and link tables, referential integrity, frontend contract, Wikidata provenance and typing, regression baselines, determinism of the run, mobility, agent relations, finance, parse units, vocabulary coverage, the dating model and its meta contract. |
| 20 to 39 | Model extensions and provenance. Source reference down to the cell, anchor records, coordinates, role hygiene, composer uniqueness, mobility clusters and events, term conformance against RiC-O and AgRelOn, stage parts and performances, quality flags, document vocabulary, freshness of the published copy, identifier stability, index completeness, the dropdown export, the confirmed modelling rules, calendar validity of the dates. |
| 40 to 52 | Artefacts beside the dataset. Vocabulary gate in both directions, naming convention, the narrow Turtle reader of the pipeline, the generated model page, the read sites of the evaluation scripts, reconciliation and approval logic, integrity of the knowledge base, the sender side of correspondence, footer and markup hygiene of the delivered pages, link proposals, role positions of an agent relation, dating scope and rank. |
| 60 to 76 | Source layer, reports and preservation. CSV paths, orphan and unmodelled links, recording value lists, diagnostics, duplicate stage parts, report accounting, data preservation under failed input, requests, writes or backup replacement, place coordinates and the admission of authority matches. |
| `tests/frontend/` | Node unit tests of the DOM-free frontend functions, plus browser-bound pytest modules for the smoke run, stable shared-view contracts, register and holdings behaviour, map keyboard operation and basket downloads. |

The numbering has gaps and collisions. Numbers are stable identifiers rather than a continuous index, so a retired module does not free its number, and several numbers carry two modules each. A reference by number alone is therefore ambiguous and has to name the file.

Beside the numbered modules the directory holds `conftest.py` with the session-scoped fixtures and the path overrides described in [architecture.md](architecture.md) § ENV overrides, `_helpers.py` with the shared graph accessors, `fixtures/` with the baselines and the verified allowlist of external terms, `schemas/` with the JSON Schema, `tools/` with the snapshot diff and the holdings verification as command-line tools, and `frontend/` as described above.

The source-diagnostics checks compare the validator's valid target keys with the actual transformed hierarchy, including synthetic intermediate Folio parents. Isolated boundary cases preserve null-value and literal-cell semantics, deterministic join repair and the distinction between missing source content and a valid Folio row. Calendar checks assert accepted partial/season forms, rejected impossible dates and source-row W010 warnings for both midnight timestamp separators. Valid dates remain unflagged; shared processing-status normalisation accepts recorded variants while unknown values retain E004. Report links are checked from an overridden output directory. A diagnostic refactoring also needs a comparison with the former transformation output; two identical candidate runs establish determinism alone.

Relative Markdown links are checked across the root entry documents, maintained knowledge and the reports and migration evidence under `data/`. Historical statements retain their dated meaning, while their references must remain reachable after consolidation.

`test_74_pipeline_diagnostics.py` checks that a run reports data problems, `test_75_displayed_values.py` compares the displayed values with the recorded cells, and `test_76_index_and_role_preservation.py` checks composers, stage parts and roles against the index. `test_71_pipeline_preservation.py` reruns the Wikidata alignment offline on the shipped file and requires every approved match to stay with its composer.

## Vocabulary gates

`vocab/check-coverage.py` is executed as a separate process so the test and manual gate use the same entry point and expose missing terms. Its `--vacancy` direction reports declared terms without use. An editorial note beginning `unused:` may retain an intentionally unused term with its reason.

The naming gate reads Turtle with rdflib and requires uppercase class initials and lowercase property/concept initials. Anonymous class expressions are excluded. External-term existence is checked separately from RDF range compatibility; the open range deviations are recorded in [data-model.md](data-model.md).

## Integrity of the knowledge base

E identifiers address decisions; AF and QF identifiers address authority and source findings. The integrity tests require unique definitions and resolvable citations across knowledge, code, tests and vocabulary, including the finding registers under `data/reports/`. Journal files supply historical definitions and are excluded from current-term citation checks.

Further checks resolve relative Markdown links, document names and titled section references. Generated reports may be absent only when a verified producer accounts for them. Vocabulary names in backticks must be declared or explicitly identified as retired or target terms.

These checks establish referential integrity. A consolidation also needs a content review against the code and source evidence, including retained decisions, research tasks and acceptance limits. Passing link checks cannot establish that a factual statement is current.

## Frontend checks

The [M12 review](journal.md#2026-12-12-dashboard-review) found two gaps beyond the passing browser cases. `tests/frontend/test_dashboard_coverage.py` exercises the selections and downloads. Check category identity and the parent total separately. The time partition runs in `tests/frontend/test_dashboard_map.py`.

- A7. With no filters, choose `Ortsrollen + Karte`. Select Wuppertal in the map value list and add Wuppertal from the diagram list. Compare source identities across both marks. The union must count each place statement once while retaining distinct rows of the same document. Repeat for all shared cities. For Bayreuth inspect Box 5 row 198 in both panels. Preserve the recorded word even when the role mapping is absent.
- A11. Open `#statistik?ort=Bayreuth`, expand the filter evidence for `Presse (direkt)` (`press:direct`) and compare the [leaf and parent counts](journal.md#2026-12-12-m12-finish). The browser test selects the first `Presse` match and checks the leaf totals. It does not assert the key or select the parent `press`. Check the actual selection CSV and source JSON against the filter rows and document-type rows separately. Check panel CSV per mark as well. A filter definition alone cannot identify the supporting rows. For a Bayreuth reference against Zürich, inspect the filter rows for each side of the overlap and combine the current Bayreuth category with its map mark.

Node tests exercise the production DOM-free modules with real vocabulary and shipped-graph fixtures for research semantics, plus synthetic boundary cases. Shared selector integration is supplemented by independent source-backed expected sets. Filter-event tests restore browser substitutes and filter state after every run. Retired helpers lose their exclusive tests once the distinct guarantees remain covered through production paths.

Browser tests start their own local server and use isolated contexts in a session-scoped Chromium process. The server allows concurrent module loading over persistent HTTP/1.1 connections; failures report request URLs and transport errors. Playwright is required for candidate verification. Setup and commands are maintained in [README.md](../README.md). An unavailable browser supplies no verification evidence.

The standalone smoke also accepts the public application URL through `M3GIM_SMOKE_URL`. All non-empty workspaces must render content; cross-view filters and reload persistence are checked through visible chips and document counts. Development log stamps are required only when the application's environment module enables them. The graph check resolves its data relative to the application URL, including the Pages repository prefix. A successful local run alone does not establish publication.

The Bestand direct-arrival regression covers grouped and flattened records at 320, 390, 800, 1366 and 2048 pixels. It requires the addressed title and detail signature inside the viewport. A separate resize case keeps the open source while moving between four, five and six visible columns and checks usable title width and horizontal bounds (E-302).

| Area | Behaviour and source-backed checks |
|---|---|
| Shared application | Smoke visits router views and checks drawing, data stamps, filters, URL roundtrips, source navigation and console errors. WARN, FAIL or unexpected browser errors fail the run. Focused cases exercise shared search, empty cuts, explicit filter replacement, narrow sidebar controls and accessible data-state information. A real HTTP-cache regression seeds an incompatible filter module, confirms cache reuse, then opens and reloads the current dashboard at both site-root and repository-prefix addresses. It checks versioned transitive requests, shared filter state and navigation to Orte. |
| HTML/CSS integration | Shared metadata, navigation, footer and asset order match the page catalogue; standalone synchronization is deterministic and its check mode writes nothing. Browser cases preserve the exact filtered URL and focus through the skip link, verify named panels and visible matrix intersections, and exercise bounded internal scrolling with open/closed sidebars at short desktop and narrow sizes. JavaScript-disabled and failed-import cases expose usable fallback links and recovery. A held module request verifies that tab navigation becomes operable only after startup and that the first register click works. |
| Complete holdings | The verifier opens every linked basis record through grouped rows and Folio pages, waiting for the displayed signature. It checks membership, populated role/value chips, grouped dates and absence of retired source-debugging elements. Source resolution is reported separately; object row 725 is a source finding. Cell-exact preservation remains covered by dataset and export checks. |
| Bestand interaction | `NIM_023_5` supplies complete title selection/copying at two widths. `NIM_004_3` supplies the single München tooltip with admitted coordinates and a separate Wikidata link, keyboard focus, description and dismissal. Quality notes on grouped dates are keyboard-accessible; ordinary dates add no empty focus stop. Opening, switching and closing records preserve the activated row's position at 1366 and 800 pixels. |
| Document addresses and Folios | Reload restores the addressed record and convolute. Direct arrival clears sticky heads at 800 × 900, 1366 × 800 and 2048 × 1111, in grouped and flattened results. Paging updates individual titles and metadata; the fourth-page URL reloads correctly, titles remain selectable and narrow metadata stacks. |
| Basket and network exports | Actual CSV, BibTeX, JSON-LD and GEXF downloads preserve source evidence and stored-ID migration. Network downloads match the selected projection and cut in both modes. Builder comparisons test integration; literal source sets independently test meaning. |
| Shared query/search | Literal sources establish free-text Zürich 45, typed Zürich 42, bound performance-place zero and receiving 13. Legacy co-mention remains two/15 respectively. Tests check same-entry person/institution binding, missing roles, invalid predicates, complete candidate inventories, deterministic URL state and history. Browser checks cover draft versus commit, typed collisions, keyboard operation, removal, reload and source inspection outside the cut. |
| Dashboard | Treemap partition, matrix cell ID sets and binding status, document-date bins with separately preserved qualified and interval datings, source-conserving place-role Sankey, inclusive/exclusive UpSet and A/B universe/denominators use shipped and negative fixtures. Each aggregate must retain original dimension witnesses and complete source IDs. Real-browser tests operate two independent panels, same-chart pairs with different conditions, highlights retained across panel replacement, selection union/removal, explicit filtering, temporal focus, source detail, persistence and actual downloads. Full value lists and zero/missing cases remain reachable. |
| Dashboard geometry and access | Inspect real dense panels at 390, 800, 1440 and 2048 pixels before/after selection. Actual remaining container width governs stacking beside the 300-pixel detail. Check complete internal scrolling, local focus/zoom preservation, visible selected state, keyboard equivalents for drawing marks and Escape return to the correct originating panel. |
| Register navigation and shared chips | Nordwestdeutscher Rundfunk reaches its six literal source-backed documents through the institution facet with mouse or keyboard; a document query retains its three matching records. Wikidata keyboard activation leaves the filter unchanged. Register/co-mention jumps preserve the shared query and typed identity; the single shared search has a separate open action. At 390, 800 and 1440 pixels the complete Tristan document co-mention lists, internal scrolling, geometry and keyboard return remain available. The first Indizes click exposes all four registers (E-293). |
| Orte source projection and navigation | Source-key set equality against every loaded place row verifies lossless preservation and mirror deduplication. Warschau at `NIM_005_15`, source row 903, counts once. `NIM_023_5` keeps the undated Wuppertal place reference separate from 26 April 1953 (document) and 4 April 1953 (dated content statement). Boundary cases retain distinct addresses/rows, qualified dates and caveats. Browser checks cover complete source lists, distinct document counts, shared facets, local selection, explicit filtering, Chronik transfer, source navigation, missing coordinates, failed geometry, typed search focus and 390/800/1440-pixel detail geometry with scrolling and focus return. Selecting an already-visible Wien must centre it after the detail geometry settles; resizing preserves useful zoom. Zürich has no admitted coordinates and must retain all source evidence without a fabricated marker. Map keyboard navigation, escaping and undated context remain covered. |
| Chronik source projection | `NIM_023_5` separates document and statement dates; `NIM_007_11` preserves Zürich context; `NIM_005_16`/`NIM_005_17` preserve undated contractual places. Identity, typed parts and evidence stay intact. |
| Chronik temporal functions | Precision, leap years, ranges, invalid/reversed values, qualifiers, natural groups, coarse dates, compressed gaps and inverse mapping are checked. Aggregation preserves every source context, null evidence dates and original rows. Summaries preserve distinct values, recorded intervals, uncertainty and unchanged inputs. |
| Chronik in the browser | Named lanes, explicit folds, complete dense lists, nested evidence and Bestand navigation remain reachable. The 26 July 1953 group tests density; the 1924/1925 source range retains its original extent. `NIM_005_25` shows `25 Datierungen · Jänner–Dezember 1963`. The sticky year follows navigation and scrolling. The removed editorial biography contributes no source group; invalid and undated values remain accessible. |
| Netzwerk in the browser | Node centres must be visible inside the drawing bounds. Selection retains plot size, node geometry and zoom. Tab reaches the detail close control; page-level Escape returns focus to the selected node. Both projections retain their complete eligible evidence. |

The progressive-detail regressions additionally check explicit text versus typed search actions and counts, unchanged Enter selection during pointer hover, self-contained chips and complete source access after opening disclosures. Place coverage includes overview → role/all sources → document evidence → overview, with unchanged global filters, role attribution on every evidence row and all 42 Zürich documents/63 original statements retained. Dashboard, register and network disclosures keep full membership; opening a source list does not itself filter. Long opened lists must retain the complete sticky heading and close/back actions at both 390 and 1440 pixels. Explicit work/part bindings and unassigned parts remain distinct; E-301 removes the earlier single-work inference.

Screenshots establish legibility and clipping; DOM/source queries establish text, counts and membership. Conflicting observations require inspection of dimensions, transforms and visibility.

Every shared UI change must be checked in every current consumer with real dense content, before and after opening, replacing and closing selection, on narrow and wide hosts. Compare horizontal and vertical content bounds and drawing dimensions. Long lists must scroll internally, with close/back controls reachable by keyboard. The Netzwerk suite does not yet automate replacement of an open selection, so that operation needs a separate observed check when the shared behaviour changes.

Chronik geometry checks cover every laid-out group child in the shipped corpus, including decade/year scales at 390, 800 and 1366 pixels with details open and closed. Compare all group positions, heights and scroll offset across selection. The largest historical gap must remain visibly marked and compact. A single dense-day case cannot establish fit for all wrapping cases. Exact pixel constants remain implementation choices.

The E-300 interaction regressions additionally cover the single global clear action and undo/redo labels, regional map focus with stronger manual zoom retained, paired presets over an actually narrowed filter, restored panel addresses, keyboard menu dismissal and a real aggregate download. The Zürich text-search receipt `NIM_007_5_8` has no work information: selecting it must explain the empty companion matrix highlight while preserving its exact source and the shared filter. Synthetic coverage fixtures separate reference-only A records, missing work/composer data, absent binding and off-page cells. Browser checks retain matrix content after excessive saved page values and verify independent sticky header axes.

[plan.md](plan.md) records the checked revision, execution scope and human acceptance.

## Checking forms and status

Three forms of checking stay apart, because each judgement rests on something different.

- Verification is the executable suite described above. It decides whether code and dataset meet the stated invariants and counts only where it runs against the shipped code and the real data and can fail.
- Agentic review is a reading by an agent with fresh context, such as the independent partner-release audit of 2026-09-09 or the curation review of 2026-11-15 recorded in [journal.md](journal.md). Its findings are evidence, and the implementing agent integrates them only after checking them against the files.
- Scholarly validation is the judgement of the project lead or the partner researchers on whether a view or a reading of the sources is warranted and adequate for a named research purpose. [plan.md](plan.md) § Remaining acceptance names the open validations.

Every result carries one status. Agent and pipeline output is a proposal, a participant who finds a reason to doubt it marks it doubted with the evidence, and only a named person or an adopted deterministic rule confirms it. Confirmed so far are the project lead's acceptance of the treemap direction (2026-09-08), of the `0.9-rc.1` partner-review designation (E-305, 2026-09-09) and of the guided Bestand paths recorded in [plan.md](plan.md), and the manual Wikidata approvals that `scripts/verify-manual-approvals.py` checks against the live authority. The invariant suite is a deterministic rule for the technical contract only and confirms no historical reading. Everything else the application shows, including all derived and enriched values, is a proposal until the researchers validate it, and the open source findings of the data mirror stand as doubted.

## Boundaries

Model invariants cannot establish the correctness of cataloguing decisions or historical identities. The source layer remains subject to editorial correction and scholarly review. The data mirror makes missing input evidence explicit without modifying it. Strict xfails retain their named source-fix signals.

Network acceptance retains the concrete former F2 criteria. The unfiltered graph must contain every actor and mention of its linked records, with `UAKUG/NIM_023 5` as a source-backed canary. After data readiness its first unfiltered draw must complete in less than one second on the named acceptance environment; hover and click updates must complete within one animation frame. Visual acceptance covers lattice avoidance, record-node size, the second neighbourhood step, central label density and use of the drawing area. Measurements name the environment and graph size. A fast warm click cannot establish the cold-click criterion, and technical observations cannot establish human visual acceptance.

The full smoke still includes fixed waits and overlaps with focused browser tests. It remains a broad integration canary; gradual replacement should remove a check only once an equivalent behaviour check covers its failure mode. The stable-view consumer comparison uses the common selector and is complemented by independent source-backed cases. No framework migration or wholesale test renumbering is needed.

Performance measurements apply to the recorded environment. The suite does not establish universal device performance, full assistive-technology conformance, unaided completion of the research tasks or scholarly acceptance. The current verification and material limits live in [plan.md](plan.md). Possible future additions include SHACL validation and continuous integration, which the repository does not currently run.
