---
title: Implementation Plan
project:
  name: M³GIM
  repository: https://github.com/DigitalHumanitiesCraft/m3gim
status: active
language: en
version: 0.9
created: 2026-09-06
updated: 2026-12-25
authors: [Christopher Pollin]
generated-with: Codex
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
related: [INDEX, specification, research-framework, data, data-model, architecture, design, testing, journal]
---

# Implementation Plan

## Purpose and authority

[CLAUDE.md](../CLAUDE.md) owns authorisation and working rules. [specification.md](specification.md) owns requirements, open decisions and version definitions, [research-framework.md](research-framework.md) owns evaluation tasks. This plan records the current state, active follow-up work, observed user evidence and remaining acceptance. Completed implementation and verification history lives in [journal.md](journal.md) and Git; the dated verification checkpoints of September 2026 are retained in `git show 754ddfa:knowledge/plan.md`.

## Current state and next action

The [revised M12 dashboard](journal.md#2026-12-12-m12-finish) addresses A7 and A11 on the graph of `2be7ab2`. The [earlier candidate](journal.md#2026-12-12-m12-handoff) remains available at `d5d0b57` for comparison. Run the [task samples](#source-backed-task-samples) and the A12 pairs on this cut. The team owns identification of missing items and recording authority. Keep R2 separate.

The partner-review prerelease `0.9-rc.1` (E-305) is published with the visible label `Prüffassung für Projektpartner`. The annotated tag `v0.9-rc.1` resolves to `2079f27`, and the [GitHub prerelease](https://github.com/DigitalHumanitiesCraft/m3gim/releases/tag/v0.9-rc.1) carries the reviewed notes. The local project page still names that prerelease. The application header says `Research Preview`. Neither identifies the candidate revision. Tags and publication stay with the user.

E-301 governs source fidelity. Unknown types and inseparable composites remain neutral statements with their original values, an unmatched link or missing archival identifier remains a reported defect, and separate source witnesses establish neither a shared identity nor a historical occurrence. The generated and shipped JSON-LD must be graph-identical (E-107). The [quality snapshot](../data/reports/quality-snapshot.md) describes its September run. Use [source coverage](journal.md#2026-12-12-source-coverage) for the M12 document basis and the [M12 handoff](journal.md#2026-12-12-m12-handoff) for unresolved targets.

The phone tab repair reached `main` in `6e250ad`. The two interface rounds remain separate. The fifth reading of `ui-variant-r2` at `c4e2480` withheld acceptance. Keep the approved view budgets and initially folded filters. Review the outstanding reader-facing text, date grouping, live counts and phone layout on a stable revision before the next independent reading. [journal.md](journal.md) records the findings.

Use the [review cases](testing.md#frontend-checks) when repeating the technical checks. Confirm [recording authority](journal.md#2026-12-12-recording-authority) with the cataloguing team before importing corrections. Recheck the graph after any import. The project team has yet to complete A12 and T1–T10 unaided.

## Search, places and dashboard

Implementation units U1–U7 (E-296–E-300) are implemented; their unit-level evidence is in Git history. [design.md](design.md) owns the implemented interaction and geometry, [architecture.md](architecture.md) the query, evidence and state responsibilities, and [testing.md](testing.md) the test methods. E-301 supersedes their data semantics where the source-fidelity contract says so. The increment targets and scenarios below remain the acceptance frame.

### Increment targets for search, places and dashboard

This table specifies the result to demonstrate. The existing story-coverage table below remains the evidence for the implemented baseline. A planned visualization or passing aggregate test alone does not fulfil a story.

| Stories | Required user operation in the new UI | Observable success and limit |
|---|---|---|
| US1.1, US1.2 | Find Zürich, select it, inspect roles and explicit statement dates; compare place roles/countries and time. | Navigator, map, role matrix, Sankey and detail lead to identical appropriate source sets. A bound Zürich performance-place query yields zero. Geography and country enrichment limitations remain accessible. |
| US4.1 | Inspect every recorded place/event role, including datings and events with no place, and restrict their supporting documents. | The common role inventory gives complete labelled roles and distinct-document counts. Role families remain separated; geographic eligibility cannot hide a pure event/date role. Every role selection reaches its source entries. |
| US2.1–US2.3 | Find a work or spelling variant; explore composer and stage parts; open their source documents. | Treemap/type filtering and repertoire matrices retain variants and distinguish explicit bindings from unassigned parts. `NIM_004_34` cannot establish Amneris/Venus as Tristan parts. The absence of a binding remains visible and reaches its source. |
| US3.1 | Select a chart mark, open one source document and inspect its complete record detail, using `NIM_023_5`/T9. | Place, work, stage part, date, institution and participants retain their roles and separate evidence in the full record detail. The route never implies that these fields form one occurrence. |
| US3.2, US5.1, US5.3 | Follow a typed person/institution through works, places, time and role-bearing sources. | Shared search and navigation preserve the cut and identity family. Bound entity-role selections match the same source entry. Unbound work/place/house combinations are identified as document co-mentions. |
| US3.3 | Reach a contract's complete record detail from the dashboard. | Amount, currency, contract place and contracting party are shown where recorded; missing/ambiguous values remain explicit. Sparse party/status recording limits the story. No realized-income total is inferred. |
| US4.2 | Apply a contract/residence role filter and inspect the resulting time distribution and Chronik statements. | Primary anchors, own statement dates and undated context remain distinct. Sparse residence evidence does not become a continuous biographical period. |
| US5.2 | Inspect recorded roles and notes alongside names in one document. | E-301 removes inferred formal relationship nodes. Original role and note wording remains reachable; co-mention cells identify shared documents. A formal relationship view requires explicit participant and relation recording. |
| US6.1, US6.2 | Explore document-type composition and combine type, work, place, person and time. | Treemap hierarchy partitions correctly; typed filters and supported intersections are reproducible. T4 distinguishes dated documents and retained undated context, including the Brussels review. |
| US7.1–US7.4 | Read coverage, follow the exact record and authority identity, collect sources and export the result. | Source navigation, source-cell-preserving exports, external-link independence and dataset/denominator labels work from every chart and empty/missing-data state. Basket contents remain user-owned. |

### Required verification scenarios

| Check | Source or operation | Required observation |
|---|---|---|
| A1. Bound place roles | `NIM_073_33_1_3`, `NIM_137_1`; Zürich/receiving source rows | Zürich performance-place gives zero; Bayreuth includes Box 4 row 334 and Box 5 row 353 among the matching statements; Zürich receiving counts 13 supporting documents. A co-mention query retains its different meaning. Check both row evidence and document sets. |
| A2. Typed identity and query removal | Free text Zürich (45 documents), typed Zürich (42), Stadttheater Zürich; institution/place collisions Bayreuth, New York and Prinzregententheater; Nordwestdeutscher Rundfunk; `Wagner, Wieland`/`Wagner, WIeland`, `Wien`/`wien` and Cosi fan tutte variants; document suggestion `NIM_023_5` | Typing leaves cut/chips/URL/history unchanged. Enter without an active suggestion commits free text; active-option selection preserves family/raw value and only commits its filter. An entity cannot retain the draft as a hidden filter. A document suggestion selects its exact ID, while its separate open action preserves the committed cut. Removing a filter restores rare suggestions. Names and variants round-trip without Q-ID merging. |
| A3. Facets and intersections | Link kinds person/institution/work; exact/inclusive UpSet combinations | Baseline OR gives 184 and all three give 106. Exact/exclusive membership is checked against independently calculated sets. URL, undo and chip removal reproduce the same result. |
| A4. Place source conservation | All current place source rows; `NIM_005_15` Warsaw row 903 | Every source statement remains identifiable, including independent duplicate wordings; the mirrored Warsaw graph path counts once. Every Sankey stage conserves the same source-reference set and every band opens its exact sources. E-301 requires comparison against source keys, beyond the earlier 652-entry baseline. |
| A5. Dates | `NIM_023_5`, `NIM_007_11`; partial, qualified, ranged and absent-date fixtures | Wuppertal's undated place statement, document date 26 April 1953 and content date 4 April remain distinct. E-301 uses the document date for the shared time filter. Time-window application names retained undated context. |
| A6. Complete aggregation | Treemap direct parent plus child types; missing type; dense matrices; tied tails; repeated and unlocated event/date roles; explicit, derived and unbound work/part fixtures | Parents and children partition as specified. Visible counts equal supporting IDs. Every row/category/source and role family remains accessible; a top-N preview cannot become an evidence ceiling. Work/part cells retain their binding status and no unbound role becomes a secure assignment. Zero and empty values render honestly. |
| A7. Coordinated panels | All chart choices, two instances of the same choice, replace/add/remove/select/filter/clear and each panel's stated focus/overview operation | Companion highlight equals the source document-ID intersection, even when the originating unit is source statements. Multiple marks form the declared union with deduplicated witnesses. Sorting, local focus, geometric zoom or panel swap never changes the shared cut. Exactly one dashboard-wide detail/controller serves both panels; replacing a panel cannot remove it, duplicate it or leak callbacks. |
| A8. Whole-frontend integration | Bestand, each of the four registers, Chronik, Orte, Netzwerk, Dashboard and Korb | Same shared search/filter semantics in every research view, source chips retain actions and external links, Folio URLs/paging work and Korb membership is unchanged by filtering. Static information pages and generated navigation remain consistent. |
| A9. Geometry and access | Real dense content at 390, 800, 1440 and 2048 pixels; two dense panels plus a 300-pixel detail; normal/reduced motion; open, replace and close detail | Remaining container width governs panel stacking/dialog placement. Verify map centring after resize, bounded horizontal/vertical content, complete source scrolling and reachable close/back controls. Every selectable SVG bar, band or node has an equivalent keyboard-operable selection path, using native lists or a tested roving interaction. Escape restores focus to the correct originating panel. Labels name unit and outcome. Chronik positions and network layout/zoom retain their invariants. |
| A10. Persistence and comparison | Reload, direct legacy URLs, browser back/forward, undo/redo, pinned A against B and changed dataset | Active cut, typed predicates and panel configuration restore without duplicated history events. Both comparison denominators and overlapping IDs remain visible. Invalid saved predicates and stale references cannot broaden silently. |
| A11. Actual extraction | Select an aggregate, add sources to existing Korb, download aggregate table and source exports | Downloads match independent record and dimension-witness sets and distinguish filter witnesses from further document context. They include count unit, denominator and dataset identity. Explicit basket add is a deduplicated union. Existing CSV/BibTeX/JSON-LD/GEXF and network exports retain their guarantees; source/debug columns stay out of ordinary display. |
| A12. Research interpretation | T1–T10 plus the paired-view tasks below | A researcher completes the task without coaching, identifies what is counted, distinguishes co-mention from bound assertion and cites the evidence. Agent review prepares this run but cannot replace its acceptance. |

Paired-view acceptance tasks are treemap to work/type matrix with the source documents of a selected category; temporal brush to matrix with an explanation of undated context; Sankey role to map with explicit statement/document counts and missing coordinates; and UpSet intersection to time distribution with the matching source records. An A/B task additionally asks the researcher to identify both denominators and shared documents before interpreting a difference.

### Independent review and acceptance

Separate reviewers checked the plan for source and story adequacy and the implementation with different authors for the reviewed code; their requirements are retained in A1–A12 and their corrected findings are recorded in Git history. Agent verification establishes only the recorded technical and observed-function scope.

## Open follow-up work

| Work | Observed problem or proposed result | Completion evidence |
|---|---|---|
| Register acceptance | The implementation now labels composers, separates actions and expands complete role/co-mention lists in the shared detail | A researcher reaches and interprets sourced properties, recorded roles, co-mentions and attesting documents without help |
| Work/part binding | E-301 removes the single-work inference that assigned Amneris and Venus to Tristan und Isolde through `NIM_004_34` | Verify explicit index bindings and source-local composites; retain every other part as unassigned |
| Search interpretation | The project lead accepted the revised text/place search test; common controls and bound entity/role semantics passed agent checks | Broader research interpretation of role-bound and co-mentioned results remains part of A12 |
| Orte and dashboard acceptance | The compact navigator and coordinated panels implement the approved direction | The [review cases](testing.md#frontend-checks) verify the union of place statements and separate selection and filter evidence. Check how researchers interpret the scope of the role picker and the exported units. |
| Human acceptance | A12 and T1–T10 await unaided evaluation. T5 and T8 lack positive examples under E-301. | Record successful research interpretation and remaining failures separately |

## Place evidence and remaining mobility scope

The project lead approved a place-evidence view on 2026-09-08 after examining the user stories and actual date/place coverage (E-294). The former station/trajectory draft is superseded. [specification.md](specification.md) owns the revised stories and [design.md](design.md) the implemented interaction.

The E-301 frontend projection counts one place statement per distinct tuple of record, source sheet and row, data point and place, grouped under place-name labels. Only part of these statements carry admitted coordinates. Contract-place statements describe source rows and cannot establish a number of contracts or engagements. Earlier projections counted source rows twice where a flat location and a dated annotation used different technical role fields, and included unapproved authority assignments and coordinates copied between namesakes; those counts are superseded.

Zürich currently has no admitted coordinates. Its complete list/detail evidence remains accessible, but it cannot supply a map marker or a geographic zoom target. Regional focus and zoom preservation are tested with the explicitly located Wien. Restoring a Zürich marker requires a recorded or explicitly reviewed authority assignment; name similarity alone does not authorise it.

Historical stays, realized appearances and travel connections still need binding and scholarly source assessment. Departure and destination must belong to one journey and actor before a directed connection is warranted. Correspondence endpoints require the same source connection; chronological succession alone does not establish a route. The decided occurrence model remains unimplemented.

## Guided user walkthrough

| Path | User observation | Remaining check |
|---|---|---|
| Search/map/dashboard follow-up, 2026-09-08 (E-300) | Search test accepted; closer city zoom and clearer reset/history/dashboard controls requested; subsequent testing and optimisation delegated to agents | Delegated browser and source checks completed; unassisted research interpretation remains separate |
| Bestand, `NIM_023_5` (T1/T9) | Found quickly through the convolute; participants and Wuppertal's performance-place role were readable | Cross-view interpretation; distinguish record date 26 April 1953, rehearsal 3 April and performance 4 April; the spoken rehearsal date was corrected against the screenshot |
| Folio paging (T7), `NIM_007_5` | Control found, content change observed, page 4 reopened from its URL | This exact paging/address path is user-confirmed; retest the subsequently added individual title |
| Bestand fixes M6a–M6e | Tooltip, title selection and scroll defects were reported and fixes implemented | Targeted visual retest of the single tooltip, copying, stable opening and responsive detail head |
| Werkregister (US2.2), Tristan und Isolde | Work and document evidence reached; composer recognised on the second look; actions, relations and hidden roles confused | Re-evaluate after register improvements; successful navigation is partial acceptance evidence |
| Orte (T1/US1.1), 2026-09-08 | The project lead sees improvement after E-294 and requests reliable Zürich centring, a narrower navigator, richer details and one common search | Positive direction feedback; revised geometry, source-bound filtering and scholarly interpretation remain unaccepted |
| Implemented dashboard screenshots, 2026-09-08 (E-296) | The project lead confirms that the shown screenshots look good | Positive visual feedback on the shown implementation. Interactive research tasks, evidence interpretation and complete version acceptance remain open. |
| Dashboard demonstrator, 2026-09-08 | The project lead explicitly likes the treemap and requests additional visualizations with overview, zoom/filter and details on demand | Approval of the treemap direction only. The external demonstrator is not an installed dashboard or a complete story/consistency check |
| Chronik and register follow-up, 2026-09-07 | Chronik title, totals and introductory explanation removed as requested. Seven existing Chronik browser cases passed; actual Chronik/Register/Bestand/Statistik rendering compared. The project lead questions the second register search and proposes reusing the network detail panel. | Chronik right panel implemented under M6g. The register detail panel is implemented under E-293; the common typed search is implemented under E-296; guided acceptance remains open |
| Remaining views | Chronik, Netzwerk, Dashboard, other registers and Korb/exports lack complete guided acceptance | Continue task examples below, including shared filters, document/event dates and actual downloads |

## Story coverage and acceptance

The story identifiers are fixed at the stories in [specification.md](specification.md#epics-and-user-stories). Every story still requires scholarly acceptance. Automated checks establish the stated technical behaviour; the source samples below prepare human interpretation.

| Story | Research operation | Technical evidence and material limit |
|---|---|---|
| US1.1 | Read place, role, date and record | Map evidence/geometry tests, actual keyboard record jump, exhaustive record provenance. Source-backed sample T1. Location and date describe their recorded context. |
| US1.2 | Restrict places by role, country and time | Shared facet and map-cut checks include empty and undated cases; unlocated places remain listed. Samples T2–T3. Missing coordinates limit drawing, and missing evidence limits historical completeness. |
| US2.1 | Read stage part, work, composer and evidence | Grouping tests cover explicit index binding, source-local composites and unassigned parts. E-301 prohibits single-work derivation. T6 supplies real-data cases. |
| US2.2 | Reach a work's composer, parts and records | Register tests cover the common binding rule, document counts and evidence links; browser checks operate register rows and jumps. Absent recording remains absent. |
| US2.3 | Discover recorded spelling variants | Shared typed search and facet-inventory tests retain separate entries. No automatic identity merge occurs. Editorial identity remains a curation task. |
| US3.1 | Inspect recorded aspects together | Record partition and source tests plus exhaustive browser detail verification. Multiple aspects remain co-mentioned until occurrence binding exists. |
| US3.2 | Follow an actor through places, works and time | Register hubs and shared-filter tests cover transfer to appropriate views. Network nodes represent actors and documents; map points represent places. T4 and T9 prepare the combined reading. |
| US3.3 | Inspect contractual conditions | Finance/model tests and contract sample NIM_023 5. Contracting-party and status recording is sparse; the story remains a proposal in the specification. |
| US4.1 | Read roles and their counts | Complete family/role inventories, source-bound query tests and actor-role matrices retain separate evidence and missing roles. Repeated mentions do not inflate record counts. |
| US4.2 | Inspect contract/residence evidence over time | Chronicle statement/context tests, dated source examples T1/T8 and dense-group browser checks. Residence evidence is sparse; absence of a point cannot establish historical absence. |
| US5.1 | Inspect actors, roles and evidence | Network completeness tests against shipped records and T9. Creator exclusion is explained and the person facet remains available. |
| US5.2 | Inspect original relationship wording and co-mention | E-301 preserves source roles and notes but removes generated relationship nodes. T5 leads to those original statements. Formal relationship exploration needs explicit recording of participants and relation kind. |
| US5.3 | Explore an actor's surroundings over time | Neighbourhood and shared-cut tests retain undated context. Interaction measurements are retained in [journal.md](journal.md). |
| US6.1 | Find records by document type | Hierarchical facet and treemap tests compare distinct record sets and preserve a complete partition. Browser checks cover type filtering, linked matrix selection and source navigation. |
| US6.2 | Combine type, work, place, person and time | Intersection tests and browser navigation/reload checks cover shared search and explicit URL replacement. T4 documents a nine-record sample and its interpretive limit. |
| US7.1 | Return to the attesting record | Exhaustive holdings verification, Folio paging and dashboard evidence lists. Aggregate evidence is a set of source-bearing records. The expanded dashboard evidence list names sheet and row where available. Technical source columns stay out of the overview (E-285). |
| US7.2 | Follow Wikidata identity | Loader/register tests cover identity attachment and missing matches; browser register checks inspect links. Historical identity correctness requires curation. |
| US7.3 | Read coverage and data state | Six-view browser test checks the common count and accessible data-state label. Map eligibility is reported separately. Unlinked archival records lie outside the application basis. |
| US7.4 | Collect and export evidence | Basket migration/reconciliation and all four format builders; actual CSV, BibTeX, JSON-LD and GEXF downloads preserve source evidence. Separate network downloads are checked in both projections. |

## Source-backed task samples

These examples were first checked against the versioned data of 2026-09-06. E-301 revises date and relationship semantics below. Record identifiers omit the common `m3gim-data:` prefix. They prepare tasks 1–10 in [research-framework.md](research-framework.md). Browser mechanisms have the coverage stated above. A researcher completing every task without help, interpreting its result and accepting the source limits remains unobserved.

| Task | Expected evidence | Interpretation to check in the human run |
|---|---|---|
| T1 | `NIM_023_5`, Wuppertal with performance-place role, Box 2 row 134; object row 257 dates the record 1953-04-26 | Read the place role and distinguish the record date from a bound performance date. |
| T2 | `NIM_004_24`, guest-performance evidence for Bayreuth, Box 1 row 577, and Salzburg, row 578; `NIM_007_4`, Lisbon, row 2982 | Follow a place-role finding to its exact source and respect mixed mentions within a document. |
| T3 | Inspect the country facet and its exact supporting location statements; compare the place names Warsaw (`NIM_005_15`, Box 1 row 903), Copenhagen (`NIM_005_25`, row 2485) and Belgrade (`NIM_073_33_1_3`, Box 4 row 341) | E-301 restricts country membership to explicitly sourced enrichment. A place name without an admitted country value cannot establish a country-filter hit. Earlier country counts included automatic authority assignments and must be rechecked. |
| T4 | Bayreuth, Tristan und Isolde and `zeitfenster: [1954, 1954]` yield nine records under E-301: `NIM_004_18`, `NIM_004_24`, `NIM_004_29`, `NIM_005_17`, `NIM_011_3`, `NIM_011_5`, `NIM_011_6`, `NIM_142_22_4`, `NIM_142_27` | `NIM_004_18`, `NIM_004_24`, `NIM_004_29` and `NIM_005_17` have no document date and remain as declared undated context. The set includes a Brussels review. Inspect the separate source statements; the result does not establish appearances in 1954. |
| T5 | `NIM_016_13` names Malaniuk as addressee at Box 2 row 330 and Rüger as author at row 331. The detail retains their recorded roles and notes; the network identifies their source document | Read the original wording. E-301 creates no formal correspondence relation from those roles or the fonds creator. Account for creator exclusion in the network. |
| T6 | `NIM_022_1_1` names Meistersinger, Tristan and Rheingold in Box 2 rows 22–24; its three stage parts remain unbound. `NIM_139_104` has one Tristan work statement, Box 6 row 17, nine bare part rows 18–26 and nine part/person rows 27–35 | Inspect all eighteen source rows. The separately recorded work does not assign these parts to Tristan. E-301 removes the earlier single-work derivation. |
| T7 | `NIM_007_5_1` advances from page one to page two; the signature and URL change and one detail stays open | Verify that the displayed page and its evidence remain citable. All 51 Folio pages were opened by the verifier. |
| T8 | `NIM_007_11` has own date 1968-11-18 at object row 135 and separate statement date 1959-09-05 from performance/rehearsal at Box 1 rows 3081/3087 | Read the separate 1959 statement groups and 1968 document group, keeping Zürich as the dispatch place on 1968-11-18. Neither 1959 statement specifies a place. |
| T9 | `NIM_023_5` carries Malaniuk as contracting party (Box 2 row 128), Fues as conductor (129), Mahler as composer (138), Herminghaus as signatory (140), institutions (135/136), Wuppertal (134) and Das Lied von der Erde (137) | Compare the appropriate view subsets, including the creator exception and places with/without coordinates. |
| T10 | Object cell B725 is blank and C725 reads `11_62`. The target of the corresponding Box 5 references remains unresolved. | Reach the source finding through the cataloguing artefacts and identify the cell requiring editorial correction. |

## Technical evidence for the human run

Checks of the versioned cut on 2026-12-12 complement the samples above. [Sheet differences](journal.md#2026-12-12-acceptance-checks) apply throughout. The [grouping correction](journal.md#2026-12-12-grouping-identifiers) preserves the identifier at each source row. It does not resolve ambiguous participation numbers or bind statements to a journey.

- T1–T2. The 1950–55 selection retains 128 records including 46 without a document date. Of 515 place statements, 56 lack a role and 36 specify a performance place. Across the full linked cut, 26 guest-role statements concern eleven documents and eight places. The Zürich city group combines six name and address forms. It has seven explicit mentions and no performance-place role among 63 statements. Wuppertal has a performance-place role without its own date. Neither a mention nor the document date proves a dated journey. Check the original for the person, event and actual travel.
- T3–T4. Switzerland has the fewest documents in the admitted country facet (two). Coverage depends on sourced enrichment. The nine-record intersection above is reproducible. Check each person and role against the selected document.
- T5. The graph contains no formal `hasAgentRelation`. The role pair is inspectable. A positive relationship claim requires independent evidence from the original.
- T6–T7. Verified independent role chips in both samples and navigation to `NIM_007_5_2` with a changed signature and URL in one detail. Check source meaning and citability.
- T8. The 1959 statements appear in Chronik, but the document year is 1968. This sample demonstrates separate dates. It cannot satisfy a requirement for a derived document year.
- T9–T10. The place drill-down preserves the filter. Wuppertal lacks admitted coordinates. Check exclusions and return to the witness. B725 is blank in both object tables and C725 reads `11_62`. The [handover](../data/reports/source-errors-handover-2026-09-01.md) identifies the defect. The intended signature needs editorial confirmation.
- For the [revised place comparison](journal.md#2026-12-12-source-coverage), ask the reader to distinguish the role selection within the evidence list from applying a document filter. The [independent A12 exercise](journal.md#2026-12-12-dashboard-reading) covered the place pair and A/B comparison. The team run is outstanding. Record success, wrong turns and stalls for each unaided task and the five paired comparisons above. Ask for the unit, overlap where applicable, the source row and the limits of the claim. Record T5 and T8 limitations explicitly before judging task success.

## Source and model limits requiring acceptance

The source checks identify link rows without matching records, object row 725 without a signature, records marked as worked on without links, role/type values outside the value list and named links without a type. The browser source comparison also reports the missing object. Their counts overlap and must not be added as a count of affected records. E-301 preserves document, activity and typeless statements neutrally whenever their archival object can be resolved; the former claim that these statements lack a pipeline representation is superseded. The source defects remain visible and require corrections in the recording itself.

Missing records and links limit completeness for tasks 1–6, 8 and 9. Invalid or missing roles/types constrain role, contract and document-type interpretation. Neutral activity statements include engagement and radio-recording wording from Box 2; they establish no realized appearance. The maintained [data.md](data.md) and the [source handover list](../data/reports/source-errors-handover-2026-09-01.md) own these findings. Acceptance must name the admitted limits or require source correction; a blanket “expected red” label is insufficient.

Further limits remain the ambiguous work/part binding, sparse residence and contracting-party evidence, source dating qualifiers, unresolved identities and incomplete location coverage. The decided occurrence model, editorial identity decisions and partner-side recording changes remain outside this stabilisation increment. [specification.md](specification.md) § Open decisions is the single address for those decisions.

## Remaining acceptance

After technical verification, the project lead runs T1–T10 and the five [A12 comparisons](#required-verification-scenarios) without coaching on the recorded examples and current data state, records interpretation failures or accepted limits, and decides version 0.9. Partner acceptance establishes 1.0 under the existing definition. Publication, archiving and external communication do not follow from a local commit.
