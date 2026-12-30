---
title: Specification
project:
  name: M³GIM
  repository: https://github.com/DigitalHumanitiesCraft/m3gim
status: reviewed
language: en
version: 0.9
created: 2026-06-17
updated: 2026-12-30
authors: [Christopher Pollin]
generated-with: Codex
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Vorlage Specification
  version: 0.1
  url: https://dhcraft.org/Promptotyping/promptotyping-document/specification
knowledge-sources:
  institutions:
    Universitätsarchiv der KUG Graz: https://www.kug.ac.at
  standards:
    RiC-O: https://www.ica.org/standards/RiC/ontology
    AgRelOn: https://d-nb.info/standards/elementset/agrelon
topics: ["[[Requirements]]", "[[User Stories]]", "[[Scope]]"]
related: [research-framework, data, data-model, architecture, design, journal, testing, plan]
---

# Specification

## Project

M³GIM (Mapping Mobile Musicians) is a pilot study on the mobility and the knowledge production of the mezzo-soprano Ira Malaniuk (1919 to 2009). It is a feasibility study for an FWF follow-up project on female singers at European cultural metropolises of the nineteenth and twentieth centuries. The project lead is the professorship for historical musicology and gender studies at the University of Music and Performing Arts Graz, the cooperation partners are the university archive of that institution and DH Craft, and the Centre for Information Modelling at the University of Graz advises. The technical core is a Python pipeline that transforms the archival recording into JSON-LD and a static single-page application on GitHub Pages, reachable at https://dhcraft.org/m3gim. Theory and research questions are in [research-framework.md](research-framework.md).

### Source material

The material is the fonds UAKUG/NIM at the university archive of the KUG Graz, the partial estate of the creator of the fonds, in the three holdings groups main holdings, posters and sound carriers. The archive team catalogues it after the project recording convention, and this project reads that recording rather than producing the source description itself. Source material, recording and known defects are in [data.md](data.md), the formal model in [data-model.md](data-model.md).

### Standards

- RiC-O 1.1 for the archival modelling, extended by the m3gim extension for works, performances, stage parts and mobility
- AgRelOn for agent to agent relations
- SKOS for the controlled vocabularies of document types, roles and perspectives
- JSON-LD as the serialization and the single interface between pipeline and application
- Wikidata identifiers as authority data through reconciliation and enrichment

The choice follows the claim to linked open data connectivity. The limits of authority coverage are named in [data.md](data.md).

### Licence

Code is MIT, text and data are CC BY 4.0 unless the archive decides otherwise for its material, and source material keeps its individual rights note.

## Goal and frame

The application supports source-based research into mobility and knowledge production. Recorded statements remain traceable to their documents, with source roles, uncertainty and cataloguing gaps preserved. Researchers interpret the historical connections. The stable interaction and evidence contract is defined below.

The pilot evaluates whether RiC-O 1.1, the m3gim extension and AgRelOn support this material and a follow-up study. Completeness of the fonds is outside the pilot's claim. A static application on GitHub Pages keeps the result available without operating a backend across funding interruptions.

## Requirements

### Functional

- One result set, shared by all views and restricted through the facets of the one left sidebar.
- Every data point visible with its role and a way back to the record that carries it. Technical source cells remain available in data and exports (E-285).
- The four registers of recorded person, institution, place and work mentions as entry points, with separately sourced authority references where an identity is explicitly recorded or approved.
- The Korb as a collection across views, with an export that carries source cells and links.
- The data state of the dataset named in every view.

The requirements per research question are set out as epics and stories below and are not repeated here.

### Non-functional

- No backend, no build chain, all data loaded at start, deliverable as static files.
- `docs/data/m3gim.jsonld` is the single archival data source of the frontend, and no count is hard coded in the application. E-301 removes the former editorial context layer from the research interface.
- Reproducible, meaning versioned source exports and a pipeline that derives the same dataset from them.
- Connectable to linked open data through RiC-O 1.1, AgRelOn, SKOS and Wikidata identifiers.
- Archival assertions must preserve the source metadata without added historical interpretation. E-301 removes inferred values and the editorial biography layer from the research interface. Original values, uncertainty and property-level provenance remain accessible.
- No pre-emptive performance optimization (E-25). A markedly larger fonds in a follow-up project would reassess this.
- Interface strings and Datenspiegel findings are German. Knowledge is English by default; the partner-facing recording guide stays German.

## Epics and user stories

The stories operationalize the stable research contract below. They require visible evidence, filtering and a path to the source across changing data states. Historical interpretation remains part of the human evaluation.

The seven epics are questions put to the fonds. The [talk abstract](research-framework.md#the-talk-perspective) documents the perspective behind them. The repository holds no dated source in which the project partners put the questions themselves. Their relation to the research questions is set out in [research-framework.md](research-framework.md#research-epics), and the [personas](research-framework.md#personas) are described there. A story is fulfilled when the data points it names are visible, filterable and lead back to the record. Acceptance combines the [research tasks](research-framework.md#evaluation) and the [A12 comparisons](plan.md#required-verification-scenarios). Where the dataset carries a dimension only in part, the story says so, and [plan.md](plan.md) records implementation gaps and acceptance evidence for each story.

Each story has a fixed identifier, which stays with it when the order changes. All of them are proposals, and no researcher has confirmed a wording. The occasion for adopting, rewording or dropping them is the run of the task set by the project partners for version 1.0 ([evaluation](research-framework.md#evaluation)). Status names the tasks that put a story to the test in that run. Today says whether the interface meets the story, read from the code on 2026-12-25 without running a test.

### Epic 1. Which places does the estate attest?

- **US1.1** As a musicologist I want to see every place data point of the result set with the place role in which the place stands at the record, the date explicitly attached to that place statement, and the attesting record, so that I can compare place references and cite their evidence. Document dates and the document time anchor remain separately labelled.
  - Accepted when I choose a place and can name for each of its statements the role, its own date or the absence of one, and the signature of the record.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T1.
  - Today: met. The sources of a place list role, place wording, both dates and record (`docs/js/views/karte-detail.js`).
  - Derivation: FF1 and FF4.
- **US1.2** As a musicologist I want to group places by country and by time and restrict the result set by place role, time and country, without any role being excluded silently, so that I can compare the geographical distribution of indexed documents and inspect its dating and coverage limits.
  - Accepted when I can name the countries the fonds attests, say which is attested most thinly, and see how many places have no country or date.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T2 and T3.
  - Today: partly met. The facets for country and role exist (`docs/js/ui/sidebar-facets.js`), but only places with sourced enrichment have a country.
  - Derivation: FF1 and FF4.

The dataset carries the place with its role and the record. A date stands at the place where the annotation carries both, and country coverage depends on location enrichment. Place-role and country facets restrict the shared document cut. The Orte view provides the primary place list and complete source evidence, with an optional geographic companion. Selection opens evidence without changing the shared filter; filtering and transfer to the Chronik are explicit actions. Shared place and role facets count distinct attesting documents. Dashboard role bands count place statements. The role picker narrows the evidence list only. Downloads retain the full selection and identify filter evidence separately. Multiple graph paths from one source row count as one place statement, while independent rows remain separate. A journey or realized appearance requires additional evidence binding and scholarly source assessment (E-294).

### Epic 2. Which stage parts did she sing?

- **US2.1** As a musicologist I want to see every stage part with its work and composer where the fonds names them, and the records that carry it, so that I can reconstruct her repertoire from the fonds.
  - Accepted when I choose a stage part and can say which work the fonds assigns to it, or that it assigns none, and open the records.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T6.
  - Today: partly met. The dashboard lists stage parts with their records and the pairs of work and part (`docs/js/views/statistik-data.js`). Many parts are recorded without a work, and a document can name the parts of a whole cast without saying which one she sang.
  - Derivation: FF2 and FF3.
- **US2.2** As a musicologist I want to see every work with its composer and the stage parts the fonds assigns to it, and reach the records from there, so that I can judge how well a work of her repertoire is documented.
  - Accepted when I choose a work and can name its composer, the assigned parts and the records without leaving for a second search.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T6. A [guided walkthrough](plan.md#guided-user-walkthrough) reached work and records and left the presentation open.
  - Today: partly met. The register entry of a work gives composer and records (`docs/js/views/indizes.js`) and no stage parts, which stand in the dashboard and in the record.
  - Derivation: FF2 and FF3.
- **US2.3** As a musicologist I want to recognise when the same work or stage part appears under several spellings, so that I do not mistake one work for two or miss records under another spelling. The tool merges nothing the recording keeps apart.
  - Accepted when I look for a work with known variants and find all its spellings next to each other, each with its own records.
  - Status: proposal (agent), 2026-12-25, occasion partner run, no task of its own yet.
  - Today: partly met. The variants remain separate entries and the search finds them (`docs/js/ui/search-data.js`), but nothing indicates that two spellings may mean the same work.
  - Derivation: FF2 and the source fidelity of E-301.

The dataset carries stage part and work as separately recorded components. A work–part binding is displayed only where an explicit source statement or the work index records it, with that source identified. A document naming exactly one work supplies no additional binding. Source names remain unchanged; search folding cannot merge identities (E-301).

### Epic 3. Where did she sing what, when, and for which house?

- **US3.1** As a musicologist I want to read at one record every data point together, place, work, stage part, date, institution and participants, each with its role and attesting record, so that I decide myself what forms one appearance.
  - Accepted when I open one record, can name all its data points with their roles and can say which of them the source itself connects.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T9.
  - Today: met at the level of the record (`docs/js/views/record-detail.js`). The recording does not yet bind data points into one occurrence.
  - Derivation: FF1, FF2 and FF3.
- **US3.2** As a musicologist I want to choose an institution or a person and see the places, works, times and records connected with it, so that I can find out what her work with a house or a colleague consisted of.
  - Accepted when I choose a house and can name works, places and dated records that stand with it, and can tell from the display that they are only mentioned in the same document.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T4 and T9.
  - Today: met as mention in the same document (`docs/js/views/indizes-data.js`, `docs/js/views/indizes-detail.js`).
  - Derivation: FF1 and FF3.
- **US3.3** As a musicologist I want to see fee, currency, contract place and contracting party at contracts, so that I can read the conditions of her work.
  - Accepted when I open a contract and can name fee, currency, place and contracting party, or see which of them is not recorded.
  - Status: proposal from the data (agent), 2026-12-25, occasion partner run, no task of its own yet.
  - Today: partly met. Fee and currency stand in the record (`docs/js/views/record-chips.js`), the contracting party is barely recorded, and a missing value is not named.
  - Derivation: FF1 and the contracts in the fonds ([data.md](data.md)).

The dataset carries every data point at record level with its source cell. A role stands at most of them, not at all. The institution per performance and the binding of the data points into one occurrence come with the next recording stage (§ Occurrence). The third story is a proposal from the data, not a partner question. Fee, currency and contract place are attested, the contracting party barely.

### Epic 4. In which ways was she mobile?

- **US4.1** As a musicologist I want to see the roles in which places and events are recorded, guest performance, performance, season, contract, residence, journey, dispatch and the others, each with its count in the result set, and restrict the result set by them, so that I can keep her forms of mobility apart and compare how well each is documented.
  - Accepted when I restrict the result set to guest performances and can name the attesting places and the roles in which the other places stand.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T2.
  - Today: met. The facet Verknüpfung lists types and roles with their counts and filters by them (`docs/js/ui/sidebar-facets.js`).
  - Derivation: FF1 and FF4.
- **US4.2** As a musicologist I want to see contracts and residence data points in time, so that I can read her fixed ties to houses and places in sequence.
  - Accepted when I restrict the Chronik to contracts and residence and can name their order and the statements without a date.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T1 and T8 in part.
  - Today: partly met. The Chronik orders dated statements (`docs/js/views/chronik-timeline-data.js`), but residence is recorded too sparsely for a sequence.
  - Derivation: FF4.

Every role used in the dataset is exported as a concept with a label (E-254). The shared link-type and role facet counts and filters its attesting documents. Residence evidence remains too sparse to establish a sequence. The researcher interprets what a recorded role means for mobility.

### Epic 5. With whom did she work?

- **US5.1** As a musicologist I want to see every person and institution that stands with her at a record, with the agent role in which it stands there, and the record, so that I can determine who took part in her work and in which function.
  - Accepted when I choose a record and can name every person and institution with its role, and find each of them again in the network or learn why it is left out there.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T9.
  - Today: met. The network joins persons and institutions through their documents and leaves the creator of the fonds out (`docs/js/views/netzwerk.js`). The roles stand at the record.
  - Derivation: FF1 and FF3.
- **US5.2** As a musicologist I want to see recorded relations with their kind, correspondence, colleagueship, patronage and the others, and distinguish them from mere co-mention at the same record, so that I do not take a shared document for a working relationship.
  - Accepted when I can name one recorded relation with its kind and document and one pair that is only mentioned together.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T5.
  - Today: not met. The dataset holds no formal relation, so only the recorded wording at the record can be read (`docs/js/views/record-chips.js`).
  - Derivation: FF1 and FF3.
- **US5.3** As a musicologist I want to move from a person or institution to its surroundings, persons, places, works, houses, and restrict the result set by time, so that I can follow how her circle of colleagues and houses changed.
  - Accepted when I choose a person, narrow the years and can name who and what still stands with that person, and which records without a date remain in the result.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T4 in part.
  - Today: met as mention in the same document, with undated records kept as such (`docs/js/views/indizes-data.js`).
  - Derivation: FF1 and FF3.

The current dataset carries person roles and original notes alongside document co-mentions. E-301 removes relationships previously generated from those roles or notes. A formal relationship requires an explicit source statement identifying its participants and kind; the current export supplies no such relationship nodes. The relationship story therefore remains limited to inspection of the recorded wording.

### Epic 6. How did her knowledge travel?

- **US6.1** As a musicologist I want to see records by their document type, programme, press, broadcast, recording, letter, contract, photograph and the others, and restrict the result set by type, so that I can tell through which media her work was received and passed on.
  - Accepted when I choose a document type and can say how many records of the result set belong to it, those of its subtypes included.
  - Status: proposal (agent), 2026-12-25, occasion partner run, no task of its own yet.
  - Today: met. The type tree in the sidebar and the treemap of the dashboard show and filter the types (`docs/js/ui/sidebar-status.js`, `docs/js/views/statistik-data.js`).
  - Derivation: FF3.
- **US6.2** As a musicologist I want to combine document type with work, place, person or time, for instance every press report on a stage part at a place, so that I can follow how one part or appearance was reported.
  - Accepted when I combine type, work, place and year, open a record of the result and can say whether it supports a performance or only names both.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T4.
  - Today: partly met. Work, place, person and time combine freely with the type (`docs/js/data/records-for.js`). A stage part has no facet, so the example works only through the dashboard, which crosses document types with stage parts (`docs/js/views/statistik-data.js`).
  - Derivation: FF3.

The dataset carries the document types with their vocabulary hierarchy, a few groups over a flat remainder. The combination is the shared faceted filtering of the sidebar.

### Epic 7. What is a statement based on?

- **US7.1** As a researcher I want to reach the record from every data point in every view, with signature, title and convolute, so that I can cite it. Exports retain the technical source cells.
  - Accepted when I start from any mark or entry, reach the record and can write down signature, title and convolute.
  - Status: proposal (agent), 2026-12-25, occasion partner run, T7.
  - Today: met. Views link into the Bestand, where the record opens (`docs/js/views/karte-detail.js`, `docs/js/views/record-detail.js`).
  - Derivation: all four research questions.
- **US7.2** As a researcher I want to see at every normalized person, institution, place and work whether it is matched to Wikidata, and go there, so that I can check which person or place is meant.
  - Accepted when I choose an entry and see either a link that opens the matching Wikidata item or that there is none.
  - Status: proposal (agent), 2026-12-25, occasion partner run, no task of its own yet.
  - Today: met where a match is recorded (`docs/js/views/indizes.js`). Whether the match is right remains a question of curation.
  - Derivation: connectability to linked open data (§ Standards).
- **US7.3** As a researcher I want to see at every view on how many records of the current data state it rests, and the date of that data state, so that I can judge how far a finding reaches and cite the state it was made on.
  - Accepted when I can name number and date of the data state in every view.
  - Status: proposal (agent), 2026-12-25, occasion partner run, no task of its own yet.
  - Today: met. The number stands in the sidebar, the date in its tooltip and accessible label (`docs/js/ui/sidebar-status.js`).
  - Derivation: all four research questions, and the modeller's need for honest coverage.
- **US7.4** As a researcher I want to collect records across views in the basket and export them with their evidence and links, so that I can continue the work in my own tools and still cite each record.
  - Accepted when I collect records from two views, export them and find for each record its signature and source.
  - Status: proposal (agent), 2026-12-25, occasion partner run, no task of its own yet.
  - Today: met for CSV, BibTeX, JSON-LD and GEXF (`docs/js/views/korb.js`).
  - Derivation: all four research questions.

The dataset carries source-cell provenance and separates local mentions from their recorded or manually approved authority references. Algorithmic match candidates remain outside archival assertions. Index and Wikidata additions retain property-level provenance. The common coverage line exposes the data-state date through its tooltip and accessible label.

### What the epics leave out

The cataloguing status is not a research subject. It stays as a data point in the record detail and leaves sidebar and statistics. The cataloguing team reads the pipeline reports, not the interface. Stories that presuppose an interpretation, for instance which forms of mobility the fonds does not attest, are not stories. The tool shows the roles that exist with their counts, and the absence is read by the researcher.

## Versions 0.9 and 1.0

The project lead authorised `0.9-rc.1` as the partner-review prerelease on 2026-09-09, labelled `Prüffassung für Projektpartner` and identified by Git tag `v0.9-rc.1`. It packages the technically verified application while explicitly retaining the documented source defects and pending scholarly acceptance. This designation does not change the acceptance criteria for 0.9 or 1.0. [plan.md](plan.md) owns its publication and verification state.

Version 0.9 is the state in which every story of § Epics and user stories is fulfilled in the interface as far as the dataset carries it, the data reach the interface completely and correctly, and the project lead has completed and accepted T1–T9 in the browser, T10 against the cataloguing artefacts and the five A12 comparisons without coaching. Version 1.0 is the same state after the project partners have run the task set and accepted the result. Data keep growing between and after both versions without changing either definition.

## Stable research contract

The implementation scope is the document-centred tool (E-282, E-296). One shared search, facets and the time window select linked source records across the research views. Typing previews suggestions; Enter commits free text and an active suggestion commits its original typed identity. Separate open/focus actions preserve the cut. Graph and chart selection exposes supporting evidence; applying it as a filter is explicit. An explicit filter URL replaces the previous filter; navigation without a filter query preserves it. Filter undo/redo is available across views.

The time window uses the recorded document dating with its actual precision and boundaries, with undated records retained as declared context. A content date cannot silently replace a missing document date (E-301). A map annotation keeps its own date as source evidence; it is not a second, silent time filter. Each view accounts for its eligible subset, such as located places or actors excluding the creator of the fonds. Grouped rows and aggregate counts refer back to the records they represent.

The Chronik displays every recorded document and statement date within that shared document set (E-287). Its source and entity lanes retain document context, uncertainty, undated evidence and complete access to dense groups. Dated rows do not by themselves bind co-mentioned entities into an occurrence.

Document co-mention remains distinct from a source entry that binds an entity to its own recorded role. Typed entity/role predicates enforce that binding for persons, institutions and places. Existing unbound URLs retain co-occurrence semantics and offer deliberate conversion. Neither query establishes an occurrence or a journey. Every recorded role remains accessible, including a missing role or absent display label. The planned occurrence model remains a separate extension.

The Dashboard supplies two independently configurable, coordinated views over the same cut. Treemap, matrix, time distribution, place-role Sankey, UpSet, A/B comparison and map address the research tasks in [plan.md](plan.md). Each aggregate states its counting unit and denominator and provides its complete supporting document set and dimension evidence. Mark selection coordinates the panels and opens one common detail. Comparison keeps reference A independently of the current cut B; extraction retains both the aggregate definition and its source provenance. No chart infers realized income, appearances or travel from co-mention.

## Netzwerk view

The network exposes document co-mention among persons and institutions in the shared result set. Its two-mode projection links actors to their attesting records. Its actor projection connects actors through shared records and counts distinct records as edge strength. Groups follow the model's institution classification. The creator of the fonds and her recorded variants are excluded from the drawing because their ubiquity obscures the other connections; the person facet still includes her.

Original roles and notes remain accessible at their source documents. The current graph contains no formal agent relationships. Co-mention establishes neither collaboration nor a shared appearance. Undated records remain identifiable context under the common time cut. Both projections expose their complete eligible sets without a hidden threshold.

Selection, layout, legends and detail behaviour belong to [design.md](design.md) § Views. Projection, rendering and GEXF serialization belong to [architecture.md](architecture.md) § Views.

## Views

All research views use the shared document cut. The common toolbar and sidebar own query controls; selected details expose the evidence behind an item. [design.md](design.md) owns their presentation and interaction.

| View | Research operation and evidence |
|---|---|
| Bestand | Browse linked archival records in signature and Konvolut order, inspect every recorded field and follow Folio pages. Unlinked records remain outside the application basis. |
| Chronik | Compare recorded document and statement dates in source and entity lanes, preserving precision, qualifiers, undated evidence and access to dense groups. |
| Orte | Find places and recorded roles, inspect complete source evidence, compare geographical distribution through an optional map and open the selected place in the Chronik. Document dates and explicitly dated place statements remain separate. Places without coordinates remain in the list. Historical journeys and realized appearances require source assessment and occurrence binding. |
| Register | Enter through persons, institutions, places or works, inspect sourced enrichment and document evidence, and continue into the relevant analytical view. The work register shows no stage parts. |
| Netzwerk | Inspect actor/document co-mention and follow original roles and notes under the contract above. |
| Dashboard | Coordinate two chosen visualizations, explore composition, co-mentions, temporal coverage, place-role evidence and set intersections, compare two document sets and extract the exact supporting evidence. The Dashboard uses the `statistik` route. |
| Korb | Collect records across views and export CSV, BibTeX, JSON-LD or GEXF with source cells and links sufficient to trace the evidence. |

Cataloguing status remains available in record details. Source correction uses the pipeline's cataloguing artefacts. The common coverage display names the selected records against the linked application basis and provides the data timestamp; it does not measure completeness of the entire fonds.

## Requirements for a new interface

Between November and December 2026 eight interface versions were built beside the application on `main`, two revisions of the old one and six new drafts. None was accepted, and their branches were removed on 2026-12-30. This section holds what they taught. The [journal](journal.md#2026-12-30-the-lessons-are-curated-and-the-branches-removed) records the rejections, and the [engagement report](../data/reports/activity-lists-2026-12-30.md) holds the findings on single performances.

### The question it answers

The application on `main` answers which documents mention something. The central research question is another one, where she sang what, when and for which house ([research-framework.md](research-framework.md#research-epics)). Work, part, place and date stand side by side at a document there, and the reader assembles the performance. Its views show the same documents in different forms, and none starts from what a musicologist asks. A new interface therefore starts from the performance and leads to the papers behind it.

### What the technical lead asked for

The words of December 2026 were relayed by the coordinating session. The items of November 2026 are its paraphrase of complaints about other projects, which he declared valid here as well. The last column is the requirement read from them.

| Date | Wording or paraphrase | Requirement |
|---|---|---|
| 2026-12-30 | „fidn cih nciht gut!“, on the last draft, without a reason | The idea for the picture is settled with him before anything is built. |
| 2026-12-30 | „Es ist immer noch zu dicht, es soll schön verteilt sein“ | One main thing per page, evenly spread over the area. |
| 2026-12-30 | „viel zu inübersichtlich und ai slop ui bei m3gim“ | No invented notation, no collection of small charts, no legend that has to be studied first. |
| 2026-11-15 | A main figure uses the available area (paraphrase) | The figure fills the width of the work area. |
| 2026-11-15 | No explanatory sentence above a figure, counts as a number with a tooltip (paraphrase) | The picture stands at the top. |
| 2026-11-15 | Every number and every connection leads to the data behind it (paraphrase) | Every mark opens its papers. |
| 2026-11-15 | The provenance of a statement is visible (paraphrase) | Recorded, enriched and inferred values can be told apart. |
| 2026-09-06 to 2026-09-08 | Full title at the head of a document, no repeated title or line of totals, one place for search, Zürich found reliably (paraphrase) | These hold for every version. |

A picture that answers comes before search, menu and steps, and a table with bars is no view. The interface uses German everyday words. Archival signatures are shown, sheets, rows and model identifiers are not (E-285). Pictures from the estate stay out while their rights are unresolved, and generated pictures of real persons are excluded.

### Why the drafts failed

| Draft | Idea | Why it failed | Worth keeping |
|---|---|---|---|
| 0.9.1a, the evening | every year as a staff of five lines, one for each kind of paper | an invented notation and mostly empty lines | comparing one evening paper by paper, with "nicht genannt" where a paper is silent |
| 0.9.1b, the career | years to the right, one row for each place, house or part | two legend rows, hatching and insertions before the picture can be read | the change of parts and houses over the whole career |
| 0.9.1c, the question | eight research questions with a small picture each | eight charts, none of them the main thing | the dossier of one case, which gathers all papers on Bayreuth 1953 |
| list of years | thirty years as text | too dense | |
| map | one circle for each town | most circles crowd between Cologne, Zurich and Munich, important towns lack coordinates, the fixed engagements are missing | |
| towns as large names | the towns of her fixed engagements placed at the year they begin | rejected without a reason | clear sentences on how well an entry is supported |

The reasons for the first five are readings of the coordinating session and the agent. For the last one the session suspects that a picture of the career is missing, because start, towns and years consist almost only of words and links.

### What a picture of the career can show

- Her fixed engagements cover the years 1939 to 1969 with house, place and function.
- Guest performances, concerts, recordings and training add nearly three hundred entries, most with place and time and many with work and part.
- The papers do not record the way from one place to the next. No line between two places may claim a journey.
- A geographic map needs coordinates for Zürich, Stuttgart, Graz, Paris and Brussels first.
- Work, part, place or house is missing at many entries. The gap is part of the finding and is shown as such.

### Rules for evidence

- A paper proves no more than its kind allows. A contract shows an agreement, a programme an announcement, a receipt a settlement, a review a report, and a letter a mention. A press paper dated before the evening announces it. A contract that was not fulfilled proves no appearance.
- Papers that contradict each other stand side by side, and the interface decides for none of them. For 24 July and 2 August 1953 in Bayreuth the contract names Tristan und Isolde (`NIM_023_1_1`), the printed flyer Parsifal (`NIM_073_30_1`).
- A date and a work joined only because they stand in the same paper are an inference and are marked as one. They never raise a contradiction. On 12 August 1953 this rule joined Beethoven's Ninth Symphony to an evening for which the contract names Götterdämmerung. The rule goes beyond E-301 and needs the consent of the project partners (proposal, agent, 2026-12-29).
- A performance is hers where a paper ties it to her. Where the tie is missing the question is open, and she is not reported as absent.
- A doubt is said in a plain sentence wherever the statement appears, down to the single bar in a picture. Impossible dates are shown as recorded and never corrected.
- An entry with one source says that no second paper was found among those recorded in detail, because many folders are catalogued only as a whole.

### Reading the activity lists

Her own lists (`NIM_005_15` to `NIM_005_28`) are the richest source for the career. They are recorded row by row without a number that says which rows belong together, so every entry rests on the order of the rows. These rules produced the [engagement report](../data/reports/activity-lists-2026-12-30.md). They are a proposal of the agent until the musicologists confirm them (2026-12-30).

1. A new entry starts where a date follows a row of another kind.
2. Two dates are read as beginning and end, although they can also mean two evenings.
3. A second place in one block starts a second entry with the same dates.
4. A missing place is taken from other rows that name the same house, if they agree on one place.
5. A post as opera singer, or more than half a year at one house, is a fixed engagement. Guest contracts are excepted.
6. Seasons at one house without a gap in the years form one engagement.
7. A date the calendar lacks and an end before the beginning are marked as doubtful.

The supplement `NIM_005_29` is ordered by work and names no houses, and the handwritten folios 2 to 14 are not evaluated. A common number for each engagement in the recording table would replace most of this inference.

Further papers are assigned to an entry where place, work and days agree. The pipeline does not yet do this. A paper that names her only as singer stays unconnected to the performance it reports.

### Building and testing

- The idea comes first. He sees one picture with real data and judges it before pages, navigation or checks are built.
- The density check, contrast, keyboard and overlap checks find defects. All six new drafts were rejected, among them drafts that passed the density check, so passing says nothing about whether a view is clear.
- Readers without prior knowledge show whether a view is understood. They found names under the wrong bar, doubts stated only on the last page and evidence called good that rested on a contradiction. Four rounds of approval still did not predict his judgement, because no reader was asked whether the idea convinces.
- Statements on performances are compared with the recording row by row, since each round found errors the scripts had passed.
- No researcher has tested any of the drafts.

### Corrections to the present application worth taking over

None of these stands on `main`.

- The browser back button leads to the previous tab, register or record.
- One function prepares recorded values for the reader. It writes ISO dates as German dates and removes cataloguing markers and repeated labels, while data and exports keep the recorded wording.
- The filter column starts folded at every width. The technical lead chose this on 2026-12-09, together with limits per view that replace the general density limits at 1280 by 800 pixels: Bestand 110 text elements and 12 text styles, registers 110 text elements and 50 controls, Chronik 100 and 12 styles, Orte 12 styles, Dashboard 160 text elements, 95 controls and 4 selection fields, Korb 40 text elements and 8 styles.
- A name written given name first in a row for part and performer is joined with its index heading, if exactly one heading reverses to it. About sixty persons, Ira Malaniuk among them, otherwise appear twice ([review](../data/reports/full-review-2026-12-29.md)). The recorded wording stays.
- A recorded place hangs on a neutral property of the m3gim extension with its role, because `rico:hasOrHadLocation` states that the document itself is or was at the place ([data-model.md](data-model.md#anchoring-in-rico-o)).

## Open decisions

This is the single address for decisions that are open. [journal.md](journal.md) carries the decisions that fell. The model extensions below concern further development and recording; the accepted document-centred stabilisation scope is defined above.

### Model and vocabulary

- Gendered role labels. Source forms include gendered labels, while E-63 normalises the colon suffixes and the vocabulary supplies the current display labels. The partners' requested display change remains an editorial decision. Exact original spelling remains recoverable through the source cell; colon-suffix normalisation precedes `derivedFromRole` handling.
- Explicit correspondence recording with source-bound participants and relation kind. E-301 supersedes the fonds-centred inference model; sender/addressee roles and original notes remain separate source statements.
- `sammlung` against `konvolut`, meaning whether the two names separate a physical wrapper from a thematic compilation or denote the same thing. The vocabulary carries `collection` without a `skos:broader` on `konvolut` and an editorial note holding the question open.
- The formal binding of a `StageRole` entity to its work, its relationship with the stage-part literal retained from the work index, and a separate recording index supplying work identity and voice type. StageRole entities are already implemented. The two source rows classifying `protagonist` as a person remain an editorial type finding.
- The occurrence implementation. The target model is decided (E-125, E-127, E-128), the pipeline grouping and the recording rollout are open, and until they exist the Netzwerk shows co-mention at the record and the binding of person, stage part and performance is missing from the dataset.
- Formal contract status and realization fields. Current statements in the annotation column are already retained as `rico:generalDescription` and displayed at their data points. A structured status model remains pending clarification with the cataloguing team.
- Additional recording of date precision and explicit bounds. E-301 already requires preservation of qualifiers and prohibits turning a qualified or free-text dating into an exact year. No tolerance around `circa` is inferred. Wikidata time precision is retained through the recorded value's length.
- The RDF shape of annotations and embedded identities, RiC-O range alignment for language, extent and document type, and the placement of `dataPointId` provenance. [data-model.md](data-model.md) records the present compromises.
- Approved identities for names entered twice. If every index row of a name carries the same approval, it could apply to all of them. That would return the Wikidata reference to a few persons, among them Richard Holm, whose reference dropped out when the shared identifiers were separated. Merging the duplicate rows at the source solves the same case (proposal, agent, 2026-12-29).
- A property for "ohne Datum" at the record. Without it, a document checked and found undated cannot be told from one without an entry.
- Which name a place carries. The recording guide asks for the historical name of the source and elsewhere for the heading of the Integrated Authority File, [data.md](data.md#naming-conventions-and-place-duplicates) for the customary German name.
- Processing-status vocabulary and conventions for neutral detail recording require agreement with the cataloguing team. E-301 already prohibits currency defaults; missing currencies remain missing.
- Whether the five movement types of [research-framework.md](research-framework.md) enter the model as a second mobility axis beside the five event perspectives, or whether both sets are merged.

### Acceptance and project end

- Who accepts version 0.9. § Project gives the project lead to the professorship at the KUG. The plan, the journal and the recorded feedback use the same words for the technical lead at DH Craft. If the professorship is meant, none of the recorded feedback comes from it; if the technical lead is meant, the acceptance is no scholarly judgement (doubted, agent review, 2026-12-29).
- T5 and T8. Both ask for something E-301 removed, a recorded relationship and a document year taken from a link. Proposal for T5: name for two persons in one document the roles the source records, and say why this is no recorded relationship. Proposal for T8: find a document that reports a date different from its own, and name both source rows (proposals, agent, 2026-12-29).
- The wording of the other tasks. T1, T9 and T10 need a limit, a split or a new wording, T2, T3, T4 and T6 a small addition. The reasons stand in the [task table](plan.md#source-backed-task-samples).
- Which gaps in the recording count as admitted for 0.9. The definition demands complete data, while link rows without a record and object row 725 remain open at the cataloguing team.
- The six stories without a task (US2.3, US3.3, US6.1, US7.2, US7.3, US7.4). They need a question in the task set or the statement that a technical check suffices.
- Archiving, EAD export, rights notes, dataset citation and care of the application after the project, listed in [plan.md](plan.md#before-the-project-ends).

### Interface and operation

- The picture a new interface starts from. Every draft so far was rejected ([requirements](#requirements-for-a-new-interface)). The idea is settled with the technical lead before anything is built.
- Which of the [corrections to the present application](#corrections-to-the-present-application-worth-taking-over) are taken over on `main`.
- The KUG logo in the footer, taken from the press area of the institution, whose use on the project page is to be confirmed with it.

### Repository

- The unversioned holdings in `data/_archive/`, which hold the original files of the institution beside versioned material.

Decided on 2026-12-29: details taken from the unpublished archive inventory may be used and may stand in this public repository. The technical lead at DH Craft answered the question with „ja alels wir könne alle daten nutzen!“ (relayed by the coordinating session). The question concerned details from the inventory, so the original files in `data/_archive/` stay unversioned.

## State

Implemented are the eight-step source-to-JSON-LD pipeline, its validation and cataloguing reports, the formal vocabulary and coverage checks, and the static application described above. [plan.md](plan.md) owns the current implementation, defects, verification and human acceptance. Version acceptance follows the definitions above.

Occurrence grouping remains unimplemented. Source findings are maintained in [data.md](data.md) and the [source handover list](../data/reports/source-errors-handover-2026-09-01.md); authority findings are maintained in the [reconciliation register](../data/reports/reconciliation-register.md). Zenodo archiving and EAD export remain deferred parts of an operating model.
