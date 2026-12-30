# M³GIM: Mapping Mobile Musicians

M³GIM is a digital humanities pilot study on the mobility and the knowledge production of a twentieth-century mezzo-soprano, built on the partial fonds UAKUG/NIM at the university archive of the University of Music and Performing Arts Graz. The cataloguing team records the material in tables, a Python pipeline transforms that recording into JSON-LD modelled in RiC-O 1.1 with the m3gim extension and AgRelOn, and a static single-page application on GitHub Pages links dashboard findings to records and supporting source rows. Links without an identified record remain in the [cataloguing review](knowledge/journal.md#recording-decisions). Promptotyping is the context and knowledge engineering method behind the repository, so the maintained knowledge base in `knowledge/` is the source of truth and the code is the derived artefact.

The published application is available at [dhcraft.org/m3gim](https://dhcraft.org/m3gim). It serves the pushed state of `main`. The [specification](knowledge/specification.md#requirements-for-a-new-interface) holds the requirements for a new interface, drawn from drafts that were not accepted. The [current plan](knowledge/plan.md) records the implemented state, its verification and the pending user acceptance.

The tagged [partner preview 0.9-rc.1](https://github.com/DigitalHumanitiesCraft/m3gim/releases/tag/v0.9-rc.1) identifies `2079f27`. `main` is ahead of that tag and includes the [later dashboard corrections](knowledge/journal.md#2026-12-12-m12-finish) and the [review of data, pipeline and model](data/reports/full-review-2026-12-29.md). The project lead and partners still need to assess the [tasks and paired comparisons](knowledge/plan.md#source-backed-task-samples). [CHANGELOG.md](CHANGELOG.md) records the release history.

## Structure

```text
m3gim/
|-- knowledge/               # the maintained knowledge base, entry point knowledge/INDEX.md
|-- data/
|   |-- google-spreadsheet/  # source material, versioned: object table and links as CSV, four index XLSX
|   |-- output/              # pipeline output: m3gim.jsonld and the two wikidata-*.json
|   |-- curated/             # earlier biography, kept as evidence; no script reads it
|   |-- reports/             # curation evidence, quality snapshot, finding registers, generated reports
|-- scripts/                 # pipeline and related command-line tools
|-- vocab/                   # m3gim.ttl, the formal project vocabulary, with its coverage checker
|-- tests/                   # pytest suite, plus Node unit tests and the browser smoke run under tests/frontend/
`-- docs/                    # GitHub Pages frontend, vanilla JS without a build step
```

## Technology

- Model, RiC-O 1.1 with the m3gim extension, AgRelOn for agent relations, SKOS for the controlled vocabularies
- Pipeline, Python 3.11 or newer, with `pandas`, `openpyxl` and `thefuzz[speedup]`
- Frontend, vanilla JavaScript as ES modules, locally shipped D3 v7 and fonts, no framework and no build tool
- Authority data, Wikidata identifiers through `reconcile.py` and `enrich-wikidata.py`
- Hosting, GitHub Pages

The tab bar carries three groups, Material with Bestand and the register pages of the Indizes, Perspektiven with Chronik, Orte, Netzwerk and Dashboard, and Werkzeug with the Korb. The views and their rules are described in [`knowledge/specification.md`](knowledge/specification.md) and [`knowledge/design.md`](knowledge/design.md).

The [quality snapshot](data/reports/quality-snapshot.md) describes holdings and authority coverage at generation time. The [M12 reconciliation](knowledge/journal.md#2026-12-12-m12-handoff) distinguishes graph records, linked documents and place statements. In the dashboard, choosing a role in the evidence list leaves the full selection available for export. A recorded performance place alone does not establish an appearance or a journey.

## Running it locally

Prerequisites are Python 3.11 or newer and, for the JavaScript unit tests, Node. `requirements-test.txt` includes the runtime dependencies from `requirements.txt`, so one install yields both environments.

```bash
pip install -r requirements-test.txt
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Run the server command from the repository root, then open [the local application](http://127.0.0.1:8000/) or [the Chronik](http://127.0.0.1:8000/#chronik). Reload the browser after editing frontend files. Viewing it needs no data regeneration. Use the pipeline below when source data or transformation code changes.

Shared HTML metadata, navigation, footer and stylesheet links are maintained in `scripts/_site_html.py`. Run the synchronizer after JavaScript edits as well; it versions the complete module graph through an import map so cached dependencies cannot mix application revisions. Synchronization is independent of the data pipeline; `--check` reports drift without writing files.

```bash
python scripts/sync-site-html.py
python scripts/sync-site-html.py --check
```

### Pipeline

The full run has eight steps in this order, each callable on its own:

```bash
python scripts/explore.py            # source structure        -> data/reports/exploration-report.md
python scripts/validate.py           # source check            -> data/reports/validation-report.md
python scripts/transform.py          # source to JSON-LD       -> data/output/m3gim.jsonld
python scripts/build-views.py        # local frontend copy     -> docs/data/m3gim.jsonld
python scripts/audit-data.py         # source against JSON-LD, console report only
python scripts/report-quality.py     # running figures         -> data/reports/quality-snapshot.md
python scripts/report-cataloguing.py # cataloguing worklist    -> data/reports/cataloguing-report.md
python scripts/build-model-page.py   # vocabulary to the model page -> docs/datenmodell.html
```

Outside the run stand the Wikidata alignment, export, proposal, backup and asset-building tools listed in [`knowledge/architecture.md`](knowledge/architecture.md) § Scripts outside the run.

`M3GIM_SHEETS_DIR`, `M3GIM_OUTPUT_DIR` and `M3GIM_REPORTS_DIR` redirect source, output and report directory in every step, resolved once in `scripts/_common.py` and imported from there, so `audit-data.py`, `report-quality.py` and `report-cataloguing.py` see the same data state as the transformation. `build-views.py` also honours `M3GIM_JSONLD_PATH`, `transform.py` also `M3GIM_VOCAB_PATH` and `M3GIM_ALLOW_NO_WIKIDATA`.

Three points mislead easily in a fresh clone.

- `scripts/validate.py` exits 1 as soon as the validation report carries ERROR findings. At the current data state that is the expected outcome. The findings are source errors from the cataloguing and travel to the cataloguing team through [`data/reports/source-errors-handover-2026-09-01.md`](data/reports/source-errors-handover-2026-09-01.md) and the generated cataloguing report. `audit-data.py` follows the same convention.
- The authority files `wikidata-reconciliation.json` and `wikidata-enrichment.json` are versioned in `data/output/` and are read by the transformation from the output directory. If one of them is missing there, `transform.py` aborts with exit 1, because the dataset would silently lose coordinates, life dates and occupations. A deliberate run without authority data needs `M3GIM_ALLOW_NO_WIKIDATA=1`. The guard is described in [`knowledge/architecture.md`](knowledge/architecture.md).
- `docs/data/m3gim.jsonld` is the single archival data source of the frontend and is written only by `build-views.py`. Separately, `docs/data/geo/` carries the map geometry.

### Tests

Before a push to `main`, which publishes the site, run the one check that joins a fresh pipeline run, the Node tests and the invariants without a browser:

```bash
python scripts/check-before-push.py
```

The parts and the further suites can be called on their own:

```bash
pytest tests/ -m "not slow and not data_quality"  # invariants, must always be green
pytest tests/ -m data_quality                     # Datenspiegel, red while the source carries errors
pytest tests/ -m "not slow"                       # both without the determinism test
node --test tests/frontend/*.test.mjs             # JS unit tests of the frontend
python vocab/check-coverage.py                    # vocabulary coverage, read-only console report
```

The invariants check the model, pipeline and frontend contract. Investigate any failure. The Datenspiegel tests source quality separately. Compare failures with the [recorded findings](data/reports/source-errors-handover-2026-09-01.md) before attributing them to known recording errors.

The browser suite under `tests/frontend/` starts its HTTP server and Chromium itself, with isolated contexts for the research paths. Install `pip install playwright` and `playwright install chromium`, then run `pytest tests/frontend/ -m "frontend and not data_quality"`. Browserless local runs may skip this optional dependency; candidate verification requires it. The test responsibilities and limits are in [`knowledge/testing.md`](knowledge/testing.md).

Focused checks for Chronik and the shared detail component, and for documentation changes:

```bash
python -m pytest tests/frontend/test_chronik_lanes.py tests/frontend/test_network_selection.py -q
python -m pytest tests/test_45_knowledge_integrity.py -q
```

The standalone smoke script requires a running server. To use the server on port 8000 from PowerShell:

```powershell
$env:M3GIM_SMOKE_URL = 'http://127.0.0.1:8000/'
python tests/frontend/smoke.py
```

Other shells can set the same environment variable. Without it, the script uses port 8765. The smoke run fails on warnings as well as errors.

For publication verification, set `M3GIM_SMOKE_URL` to `https://dhcraft.org/m3gim/` and run the same script. It checks visible filters and counts on the public application and resolves its dataset under the repository prefix. Development log stamps remain an additional local-only check.

## Data flow

The recording tables under `data/google-spreadsheet/` go through the pipeline into `data/output/m3gim.jsonld`, from there as a copy into `docs/data/m3gim.jsonld`, and from there into the loader of the application, which reads the whole dataset once at startup. Views derive their groups from this archival dataset in the browser.

The application preserves original source statements and distinguishes separately sourced index and Wikidata information. It adds no inferred currencies, personal relationships, work–part bindings or biographical phases. The source fidelity contract is in [`knowledge/data.md`](knowledge/data.md#source-fidelity-contract-e-301).

## Documentation

- Agent entry, [AGENTS.md](AGENTS.md) → shared [CLAUDE.md](CLAUDE.md) → [current plan](knowledge/plan.md)
- Entry into the knowledge base, [`knowledge/INDEX.md`](knowledge/INDEX.md)
- Project identity, requirements, epics and the state of the work, [`knowledge/specification.md`](knowledge/specification.md)
- Source material and known defects, [`knowledge/data.md`](knowledge/data.md), with the formal model in [`knowledge/data-model.md`](knowledge/data-model.md) and the German partner-facing [`knowledge/recording-guide.md`](knowledge/recording-guide.md)
- Pipeline and frontend reference, [`knowledge/architecture.md`](knowledge/architecture.md), the design system in [`knowledge/design.md`](knowledge/design.md)
- Test strategy, [`knowledge/testing.md`](knowledge/testing.md)
- Decisions and their reasons, [`knowledge/journal.md`](knowledge/journal.md), earlier superseded decisions and the full wording of condensed entries in [`knowledge/journal-archive.md`](knowledge/journal-archive.md)
- Open handover points, [`knowledge/journal.md`](knowledge/journal.md) § Open

## Licence

Code is MIT, see [LICENSE](LICENSE). Text, documentation, the knowledge documents and the generated data are CC BY 4.0, the decision recorded in [`knowledge/specification.md`](knowledge/specification.md). The archival source material of the fonds UAKUG/NIM is held by the university archive of the University of Music and Performing Arts Graz, stays outside these licences, and individual items carry their own rights notes.
