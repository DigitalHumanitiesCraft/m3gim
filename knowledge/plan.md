---
title: Implementation Plan
project:
  name: M³GIM
  repository: https://github.com/DigitalHumanitiesCraft/m3gim
status: active
language: en
version: 0.9
created: 2026-09-06
updated: 2026-12-30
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

The application on `main` is the stable version and the one to test. It was pushed on 2026-12-30, and the public page served the same dataset as the repository when checked. The [revised M12 dashboard](journal.md#2026-12-12-m12-finish) addresses A7 and A11 on the graph of `2be7ab2`.

The [full review of 2026-12-29](../data/reports/full-review-2026-12-29.md) lists the findings in data, code, interface and documents with a proposed order. Before the run, the open points on [acceptance](specification.md#acceptance-and-project-end) have to be decided, because T5 and T8 have no answer in the data and the acceptance role is ambiguous. The cataloguing team owns the source findings and the recording authority.

Beside `main` stands a further interface, worked out in `drafts/opening/` on the branch `0.9.1-basis` (its latest commits are local). It answers where she sang what, when and for which house, and shows the paper for every answer. Its document `knowledge/rebuild.md` on that branch holds the design, the reasons for it, the data it shows and the rejected directions. The three implementations `0.9.1a`, `0.9.1b` and `0.9.1c` and the two drafts in `drafts/start-view/` were [rejected](journal.md#2026-12-30-the-interfaces-of-the-three-new-implementations-are-rejected) and are not continued. The technical lead [rejected this interface as well](journal.md#2026-12-30-the-worked-out-interface-is-rejected) on 2026-12-30. It is not continued and not joined with the application on `main`, and no new draft begins until the idea for the picture is settled with him. The reading of the activity lists, the assignment of further papers and the contradictions found stay in use. The musicologists still have to confirm how the rows of the activity lists are grouped into engagements and how further papers were assigned to them.

The partner-review prerelease `0.9-rc.1` (E-305) is published with the visible label `Prüffassung für Projektpartner`. The annotated tag `v0.9-rc.1` resolves to `2079f27`, and the [GitHub prerelease](https://github.com/DigitalHumanitiesCraft/m3gim/releases/tag/v0.9-rc.1) carries the reviewed notes. The project page still names that prerelease. The application header says `Research Preview`. Neither identifies the candidate revision. Tags and publication stay with the user.

E-301 governs source fidelity. Unknown types and inseparable composites remain neutral statements with their original values, an unmatched link or missing archival identifier remains a reported defect, and separate source witnesses establish neither a shared identity nor a historical occurrence. The generated and shipped JSON-LD must be graph-identical (E-107). The [quality snapshot](../data/reports/quality-snapshot.md) describes its September run. Use [source coverage](journal.md#2026-12-12-source-coverage) for the M12 document basis and the [M12 handoff](journal.md#2026-12-12-m12-handoff) for unresolved targets.

The phone tab repair reached `main` in `6e250ad`. The two interface rounds remain separate. The fifth reading of `ui-variant-r2` at `c4e2480` withheld acceptance. Keep the approved view budgets and initially folded filters. If the branch is [continued](specification.md#interface-and-operation), review the outstanding reader-facing text, date grouping, live counts and phone layout on a stable revision before the next independent reading. [journal.md](journal.md) records the findings.

Use the [review cases](testing.md#frontend-checks) when repeating the technical checks. Confirm [recording authority](journal.md#2026-12-12-recording-authority) with the cataloguing team before importing corrections. Recheck the graph after any import. The project team has yet to complete A12 and T1–T10 unaided.

## Search, places and dashboard

Implementation units U1–U7 (E-296–E-300) are implemented; their unit-level evidence is in Git history. [design.md](design.md) owns the implemented interaction and geometry, [architecture.md](architecture.md) the query, evidence and state responsibilities, and [testing.md](testing.md) the test methods. E-301 supersedes their data semantics where the source-fidelity contract says so. The scenarios below remain the acceptance frame. The increment targets of September are implemented or superseded; their wording is in `git show 0ad766f:knowledge/plan.md`.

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
| US2.2 | Reach a work's composer and records | Register tests cover document counts and evidence links; browser checks operate register rows and jumps. The register shows no stage parts; they are read at the record and in the Dashboard. |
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

One row per task of [research-framework.md](research-framework.md#task-set), with the answer the versioned data give. Samples were checked against the source rows on 2026-09-06 and 2026-12-12, those marked with an asterisk again on 2026-12-29. Record identifiers omit the prefix `m3gim-data:`. Counts belong to the graph of `2be7ab2` and have to be recomputed after an import. No person has completed a task without help.

| Task | Sample and expected answer | What the answer must respect | Readiness |
|---|---|---|---|
| T1 | 1950 to 1955 gives 128 records, 46 of them undated*. `NIM_023_5` names Wuppertal as performance place (Box 2 row 134); its record date is 1953-04-26 (object row 257). | The place statement has no date of its own, so it proves no dated appearance. | Needs a limit. The selection holds 515 place statements, and "time anchor" is no term of the interface. |
| T2 | Guest performance stands in 26 statements, eleven documents and eight places: Barcelona, Bayreuth, Berlin, Brüssel, Lissabon, Salzburg, Stuttgart, Wien. Example `NIM_004_24`, Bayreuth and Salzburg (Box 1 rows 577, 578). | Roles stand at a statement, and a document can mention further places. | Needs an addition. It is open whether "the other places" means the same documents or the whole holdings. |
| T3 | The facet offers Deutschland, Österreich, Italien, Ukraine, Vereinigte Staaten, Portugal, Argentinien, Frankreich and Schweiz. Switzerland has the fewest documents (two)*. | This order reflects reviewed country values only. Zürich alone is named in 42 documents and has none*, like Warsaw, Copenhagen and Belgrade. "Switzerland" as a statement about the holdings is therefore wrong. | Needs the coverage beside the facet, otherwise the interface suggests the wrong answer. |
| T4 | Bayreuth, Tristan und Isolde and 1954 give `NIM_004_18`, `NIM_004_24`, `NIM_004_29`, `NIM_005_17`, `NIM_011_3`, `NIM_011_5`, `NIM_011_6`, `NIM_142_22_4`, `NIM_142_27`. | The first four have no document date. The set includes a review from Brussels and proves no appearance in 1954. | Needs the expected persons and roles for one of the nine. |
| T5 | No answer. The graph has no recorded relationship. `NIM_016_13` names Malaniuk as addressee and Rüger as author (Box 2 rows 330, 331). | Two roles in one letter are no recorded relationship. | Not solvable as worded. |
| T6 | `NIM_022_1_1` names Meistersinger, Tristan and Rheingold (Box 2 rows 22–24) and three stage parts. `NIM_139_104` names Tristan (Box 6 row 17), nine parts (rows 18–26) and nine parts with a person (rows 27–35). | The application shows no part bound to a work. In `NIM_022_1_1` the recording has this binding in its grouping identifiers, in `NIM_139_104` it has none. The register shows no parts, so the way leads through the record or the Dashboard. | Needs a rule whether an unbound part counts. |
| T7 | `NIM_007_5_1` leads to `NIM_007_5_2`; signature and address change, one detail stays open. | The displayed page stays citable. | Ready. |
| T8 | No answer. `NIM_007_11` is dated 1968-11-18 (object row 135) and reports 1959-09-05 (Box 1 rows 3081, 3087). Its document year stays 1968. | Link dates no longer date a document (E-301). | Not solvable as worded. |
| T9 | `NIM_023_5` names Malaniuk as contracting party (Box 2 row 128), Fues as conductor (129), Wuppertal (134), two institutions (135, 136), Das Lied von der Erde (137), Mahler as composer (138) and Herminghaus as signatory (140). The network shows three persons and two institutions. | The creator of the fonds is left out of the network, and Wuppertal has no map point. | Needs splitting. It holds several questions and asks to separate document date and time anchor, which are the same since E-301. |
| T10 | Object row 725, folio 11_62: cell B725 (signature) is empty, and 114 rows of Box 5 point to `UAKUG/NIM_137` folio 11_62*. | The intended signature needs the original. | Needs rewording. The list does not say who recorded a row, so "your own recording" cannot be answered. |

The German [test sheet](test-sheet.md) asks these tasks in a revised wording and adds the five paired comparisons as tasks 11 to 15. It asks for the roles in one letter where T5 asks for a relationship (task 5), for the earliest performance a letter names where T8 asks for a time anchor (task 8), splits T9, and names the row in T10. This wording is a proposal (agent, 2026-12-29) and becomes the task set once the project lead accepts it.

Expected answers where the sheet asks more than the table above:

| Task on the sheet | Expected answer |
|---|---|
| 2 | The holdings view shows documents, and its place facet counts every place in them. `NIM_007_4` names Lissabon also as destination and Stuttgart as place of origin. |
| 4 | Nine documents, four without a date. `NIM_011_3` has Carl-Heinz Klebe as author and Malaniuk as addressee. The letter proves no joint performance. |
| 7 | After reloading, page 5_2 is still open when it was reached through the holdings tree. Reached through a search result, it opens as a source outside the active filter, without the page arrows. |
| 8 | Dated 18 November 1968. The earliest performance named is 5 September 1959 (Box 1 row 3081). The Chronik shows both, the letter in 1968 and the performance in 1959. |
| 9 | The network shows Fues, Herminghaus, Mahler, Chorgemeinschaft Wuppertal and Volksbühne Wuppertal, and leaves out Malaniuk. Wuppertal has no map point. The filter stays. |
| 10 | The signature. The row matches no object, and 114 link rows for `UAKUG/NIM_137` folio 11_62 stay without one. Whether row 725 is that folio is unproven. |
| 11 | 44 documents name Tristan und Isolde. The largest cell is press with 17, contracts are four, namely `NIM_022_1_1`, `NIM_023_1_1`, `NIM_023_3` and `NIM_023_11`. The matrix counts documents. |
| 12 | The 46 documents without a date stay in the selection and get no bar. 77 have an exact year, five an interval. |
| 13 | 26 statements in eleven documents. Barcelona, Berlin, Brüssel, Salzburg and Stuttgart have no map point. The map shows every place named in the selected documents, so not every point is a guest performance. |
| 14 | 106 documents. Most fall in 1952 (14), 1953 (14), 1954 (11) and 1956 (10). 34 have no exact year, 29 without a date and five with an interval. |
| 15 | Bayreuth 49, Zürich 42, both 8. |

Two LLM agents without access to these answers worked through all fifteen tasks in the interface on 2026-12-29 and reached them. An independent count of the graph gives the same figures for tasks 11, 12, 14 and 15. The runs show that the tasks can be solved, they say little about the time and patience a person needs. They led to the corrected year axis and to clearer wording on the sheet. These points stayed open and need a decision on the design:

- The record detail lists the author of a letter under "Produktion" and the addressee under "Mitwirkende". A group for the parties of a document would be clearer.
- Guest performance exists as a role of places and as a role of works. Someone filtering the places misses `NIM_011_3`, which has only the work role.
- After a role is chosen, the dashboard map shows all places of the selected documents.
- The network leaves out the creator of the fonds and says so only in a tooltip.
- The comparison names its two sides only A and B, and it accepts a selection B that contains A.
- A contract date appears as "Aufführung", although a contract proves the agreement only.

For the five paired comparisons, two earlier agent readings exist and no run by a person. The [independent exercise](journal.md#2026-12-12-dashboard-reading) covered the place pair and the A/B comparison. For the place pair, ask the reader to distinguish the role selection within the evidence list from applying a document filter.

Record success, wrong turns and stalls for every task and comparison. Ask for the counted unit, the overlap where there is one, the source row and the limit of the claim.

## Source and model limits requiring acceptance

The source checks identify link rows without matching records, object row 725 without a signature, records marked as worked on without links, role/type values outside the value list and named links without a type. The browser source comparison also reports the missing object. Their counts overlap and must not be added as a count of affected records. E-301 preserves document, activity and typeless statements neutrally whenever their archival object can be resolved; the former claim that these statements lack a pipeline representation is superseded. The source defects remain visible and require corrections in the recording itself.

Missing records and links limit completeness for tasks 1–6, 8 and 9. Invalid or missing roles/types constrain role, contract and document-type interpretation. Neutral activity statements include engagement and radio-recording wording from Box 2; they establish no realized appearance. The maintained [data.md](data.md) and the [source handover list](../data/reports/source-errors-handover-2026-09-01.md) own these findings. Acceptance must name the admitted limits or require source correction; a blanket “expected red” label is insufficient.

The application does not use the [grouping identifiers](data.md#target-model-decided-and-not-built), although a few contracts already join work, part and dates through them. Further limits remain the ambiguous work/part binding, sparse residence and contracting-party evidence, source dating qualifiers, unresolved identities and incomplete location coverage. The decided occurrence model, editorial identity decisions and partner-side recording changes remain outside this stabilisation increment. [specification.md](specification.md) § Open decisions is the single address for those decisions.

## Remaining acceptance

After technical verification, the person responsible for [acceptance](specification.md#acceptance-and-project-end) runs T1–T10 and the five [A12 comparisons](#required-verification-scenarios) without coaching on the recorded examples and current data state, records interpretation failures or accepted limits, and decides version 0.9. Partner acceptance establishes 1.0 under the existing definition. Publication, archiving and external communication do not follow from a local commit.

## Before the project ends

The public page on the project names February 2027 as its end. The documents promise the following. Archiving and EAD export are deferred, and for none of the points is it recorded who does it before the end.

- The answer of the pilot, whether RiC-O 1.1, the m3gim extension and AgRelOn suffice for this material and for a follow-up study ([specification.md](specification.md#project), [research-framework.md](research-framework.md)). Material for it exists in [data-model.md](data-model.md), [data.md](data.md) and the reports.
- Archiving at Zenodo and the EAD export, or the decision to leave them to a later project.
- Rights notes per item and the licence decision of the archive.
- The run of the project partners for version 1.0.

Not promised anywhere, but needed for use after the end are a short German user guide, a citable description of the dataset that names everyone who contributed, and an arrangement for hosting, corrections and new recordings.
