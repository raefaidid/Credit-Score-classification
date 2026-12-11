# Task List: Credit Score Classification — CRISP-DM Explorer

Source spec: `SPEC.md` (revision 3)
Plan: `tasks/plan.md`
Task list target: this file (default; no external tracker configured)
Status: not started

Each task must also clear the standing Definition of Done in `tasks/plan.md`.

---

## Phase 1 — Foundation and first page

## Task 1: Scaffold the uv project, dependencies, config and theme

**Status:** [ ] Not started

**Description:** Create the runnable project skeleton: a `uv`-managed Python package, pinned runtime/dev dependencies, the central `config.py` constants, Streamlit theme, and the test harness. This is the only foundation task with no user-facing page.

**Acceptance criteria:**
- [ ] `pyproject.toml` declares Python `>=3.14`, the runtime stack (streamlit, pandas, scikit-learn, plotly, matplotlib, liac-arff, openpyxl) and dev tools (pytest, pytest-cov, ruff), with a committed `uv.lock`.
- [ ] `src/credit_score/config.py` exposes: `SEED = 42`, project paths, `SENTINELS`, `TARGET = "Credit_Score"`, identifier columns, domain rules, ordinal maps, feature-set definitions, `TEAM_WATERMARK = "GROUP_4"`, and the WEKA-equivalent labels.
- [ ] `.streamlit/config.toml` pins a fixed light theme and minimal toolbar for screenshots.
- [ ] `.gitignore` excludes `.venv/`, caches and generated `artifacts/`.
- [ ] `uv sync` succeeds and `uv run python -c "import credit_score"` exits 0.
- [ ] Git is initialized and an initial commit contains the scaffold plus existing project assets; generated artifacts remain ignored.

**Verification:**
- [ ] `uv sync`
- [ ] `uv run python -c "from credit_score import config; assert config.SEED == 42"`
- [ ] `uv run pytest tests/unit/test_config.py -q`
- [ ] `uv run ruff check .`
- [ ] `git rev-parse --is-inside-work-tree && git log -1 --oneline`

**Dependencies:** None

**Files likely touched:**
- `pyproject.toml`
- `uv.lock` (generated)
- `.streamlit/config.toml`
- `.gitignore`
- `src/credit_score/__init__.py`
- `src/credit_score/config.py`
- `tests/unit/test_config.py`

**Estimated scope:** S

---

## Task 2: Build the app shell, watermark/screenshot mode and Business Understanding page

**Status:** [ ] Not started

**Description:** Deliver the first vertical slice: a working Streamlit shell with the watermark and screenshot mode, plus the complete Business Understanding page. Later tasks add the remaining pages to the same navigation.

**Acceptance criteria:**
- [ ] `app.py` sets a wide layout, injects the fixed `GROUP_4` watermark, and registers the Business Understanding page through `st.navigation`.
- [ ] `?screenshot=1` hides the sidebar, toolbar/header/footer, padding and animations; a small exit link is available; the watermark remains visible.
- [ ] Business Understanding presents the Kaggle problem statement and task, creator/year/license/URL, project objectives, CRISP-DM A1→A4→B flow, success criteria, and the Yan et al. (2025) citation with the dataset-description mismatch caveat.
- [ ] No fabricated citation, screenshot or metric appears on the page.
- [ ] AppTest renders the page without exception and asserts the citation and watermark are present.

**Verification:**
- [ ] `uv run streamlit run app.py` and inspect at 1920×1080 and `?screenshot=1`
- [ ] `uv run pytest tests/ui/test_shell.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Task 1

**Files likely touched:**
- `app.py`
- `src/credit_score/screenshots.py`
- `app_pages/__init__.py`
- `app_pages/business_understanding.py`
- `tests/ui/test_shell.py`

**Estimated scope:** M

---

## Checkpoint 1: Foundation and Business Understanding

- [ ] `uv sync`, tests and lint pass
- [ ] App launches; Business Understanding renders with `GROUP_4` watermark
- [ ] Screenshot mode hides chrome and preserves content/watermark
- [ ] Human review before Phase 2

---

## Phase 2 — Data Understanding

## Task 3: Implement data loading, sentinel parsing and profiling

**Status:** [ ] Not started

**Description:** Add the reusable data layer that reads the CSVs without mutation, normalizes sentinel values, parses `Credit_History_Age`, and computes the WEKA-style attribute/numeric/nominal profiles used by the Data Understanding page and later cleaning.

**Acceptance criteria:**
- [ ] `load_frame(path)` reads the CSV, strips whitespace, detects `""`, `NA`, `_` and `_______` as missing, and coerces documented numeric columns, without modifying `data/*.csv`.
- [ ] `parse_credit_history_age` converts `"22 Years and 1 Months"` to 265 months, handles missing values, and rejects malformed strings predictably.
- [ ] `attribute_overview` returns 28 rows with No., name, type, missing count/%, distinct and unique.
- [ ] `profile_numeric` returns count, mean, min, max, standard deviation and missing for every numeric attribute.
- [ ] `profile_nominal` returns every value and count, including sentinel strings.
- [ ] Tests cover the 100k class counts, 12,500 customers, sentinel parsing, age parsing and profile shapes.

**Verification:**
- [ ] `uv run pytest tests/unit/test_data.py -q`
- [ ] Full-data smoke check reports 100,000 rows, 28 columns and the known class distribution
- [ ] `uv run ruff check .`

**Dependencies:** Task 1

**Files likely touched:**
- `src/credit_score/data.py`
- `src/credit_score/config.py`
- `tests/unit/test_data.py`

**Estimated scope:** M

---

## Task 4: Build the Data Understanding page

**Status:** [ ] Not started

**Description:** Deliver the Data Understanding vertical slice with the information density of a WEKA Preprocess panel, including the raw 20-row screenshot preview.

**Acceptance criteria:**
- [ ] Page shows the current relation block, 28-attribute overview, selected-attribute panel, numeric profile, nominal profile, missing table, impossible-range/duplicate tables, class distribution and per-customer row counts.
- [ ] Histograms/boxplots expose the real noise and outliers (`Age` −500…8698, `Interest_Rate` up to 5797, etc.).
- [ ] Raw 20-row preview shows all columns and downloads a valid 300 DPI PNG with the watermark.
- [ ] Full 100k data is the default; the 20k quick-preview toggle works.
- [ ] Every panel is headed and bordered; screenshot mode shows no clipping of required content.
- [ ] AppTest renders without exception and asserts key profile values.

**Verification:**
- [ ] `uv run streamlit run app.py` and inspect the page at 1920×1080 and `?screenshot=1`
- [ ] Compare displayed row/column/class counts against the spec facts
- [ ] `uv run pytest tests/ui/test_data_understanding.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Tasks 2, 3

**Files likely touched:**
- `app_pages/data_understanding.py`
- `app.py`
- `src/credit_score/plots.py`
- `src/credit_score/preview.py`
- `tests/ui/test_data_understanding.py`

**Estimated scope:** M

---

## Checkpoint 2: Data Understanding

- [ ] Profile counts match 100,000 rows / 28 columns / 12,500 customers
- [ ] Missing, noise and outlier evidence renders
- [ ] 20-row raw preview PNG is legible
- [ ] Human review before Phase 3

---

## Phase 3 — Data Preparation

## Task 5: Implement ARFF I/O and the A2 cleaning engine

**Status:** [ ] Not started

**Description:** Build the artifact writer/reader and the cleaning engine that turns raw data into `file_cleaned.arff`, including sentinel cleanup, domain rules, imputation, duplicate removal, outlier winsorising and a decision report.

**Acceptance criteria:**
- [ ] ARFF writer emits relation, attribute types, nominal values and `?` for missing; reader round-trips without type/value loss.
- [ ] Cleaning drops `ID`, `Customer_ID`, `Name` and `SSN`; never includes the target as a feature.
- [ ] Cleaning applies the documented domain rules, parses credit-history months, imputes mean numeric/mode nominal, removes exact duplicates and winsorises continuous outliers at the 1st/99th percentile.
- [ ] `CleaningReport` records rows in/out, dropped columns, replaced missing values and per-rule treatment counts.
- [ ] Input frames and source CSVs are not mutated.
- [ ] Unit tests cover each rule plus a valid ARFF round-trip.

**Verification:**
- [ ] `uv run pytest tests/unit/test_cleaning.py tests/unit/test_arff_io.py -q`
- [ ] Write a cleaned ARFF from a 500-row fixture and re-read it; attribute count and values match
- [ ] `uv run ruff check .`

**Dependencies:** Task 3

**Files likely touched:**
- `src/credit_score/arff_io.py`
- `src/credit_score/cleaning.py`
- `src/credit_score/config.py`
- `tests/unit/test_arff_io.py`
- `tests/unit/test_cleaning.py`

**Estimated scope:** M

---

## Task 6: Build the A2 Cleaning tab and `file_cleaned.arff` download

**Status:** [ ] Not started

**Description:** Deliver the A2 vertical slice: a Data Preparation page with a runnable Cleaning tab, decision log, artifact write and screenshot-ready preview.

**Acceptance criteria:**
- [ ] Data Preparation page registers with A2/A3/A4 tabs; A2 has an explicit Run button and blocked-state messaging.
- [ ] Run writes `artifacts/cleaned/file_cleaned.arff` and a manifest entry, validates the ARFF by re-reading it, and offers the download.
- [ ] Decision log shows issue, affected attributes, count, treatment, WEKA-equivalent label and reason for every cleaning rule.
- [ ] First 20 cleaned rows show all columns and download as a PNG with watermark.
- [ ] Results cache by data hash + seed; re-running unchanged inputs does not recompute.
- [ ] AppTest renders without exception and asserts the download control exists.

**Verification:**
- [ ] `uv run streamlit run app.py`, run Cleaning, download and re-read `file_cleaned.arff`
- [ ] Confirm no `ID`/`Name`/`SSN` columns and no sentinel strings in modelled columns
- [ ] `uv run pytest tests/ui/test_cleaning_page.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Tasks 4, 5

**Files likely touched:**
- `app_pages/data_preparation.py`
- `app.py`
- `src/credit_score/artifacts.py`
- `tests/ui/test_cleaning_page.py`

**Estimated scope:** M

---

## Checkpoint 3: Cleaning

- [ ] `file_cleaned.arff` re-reads cleanly
- [ ] Decision log explains every treatment
- [ ] 20-row all-column preview works
- [ ] Human review before Task 7

---

## Task 7: Implement the A3 transformation engine

**Status:** [ ] Not started

**Description:** Add construction, ordinal encoding and discretisation in a deterministic, documented transformation pipeline that produces the processed frame and a transformation log. Normalisation is reviewed but not applied.

**Acceptance criteria:**
- [ ] `Debt_to_Income = Outstanding_Debt / Annual_Income`, `EMI_to_Income = Total_EMI_per_month / Monthly_Inhand_Salary`, `Total_Accounts = Num_Bank_Accounts + Num_Credit_Card`, with zero-safe denominators and missing propagation.
- [ ] `Credit_Mix` maps Bad=0/Standard=1/Good=2; `Payment_of_Min_Amount` maps No=0/Yes=1; `NM` is treated as missing and mode-imputed before encoding; originals are replaced by the `_Ord` columns.
- [ ] `Age_Band` has 4 equal-frequency bins and `Credit_History_Band` has 3; raw continuous columns remain.
- [ ] Normalisation is reviewed but not applied; the transformation log records why J48 does not need it.
- [ ] Transformation log records attribute, operation, WEKA label, options and before/after summary.
- [ ] Tests cover zero income/salary, missing values, bin boundaries, mapping direction and report-only bands.

**Verification:**
- [ ] `uv run pytest tests/unit/test_transformation.py -q`
- [ ] Inspect constructed columns, band boundaries and the ordinal mapping table
- [ ] `uv run ruff check .`

**Dependencies:** Task 5

**Files likely touched:**
- `src/credit_score/transformation.py`
- `src/credit_score/config.py`
- `tests/unit/test_transformation.py`

**Estimated scope:** M

---

## Task 8: Build the A3 Transformation tab and `file_processed.arff` download

**Status:** [ ] Not started

**Description:** Deliver the A3 vertical slice with the ordinal mapping table, transformation log and processed dataset export.

**Acceptance criteria:**
- [ ] A3 tab runs the transformation on cleaned data and writes `artifacts/processed/file_processed.arff` plus a manifest entry.
- [ ] Page shows the ordinal mapping table, transformation log, before/after summaries and the first 20 processed rows with all columns.
- [ ] `file_processed.arff` validates by re-reading and includes constructed attributes and report-only bands.
- [ ] A3 is blocked with an explanation until cleaned data exists.
- [ ] 20-row preview PNG downloads with the watermark.
- [ ] AppTest renders without exception.

**Verification:**
- [ ] `uv run streamlit run app.py`, run A3, download and re-read `file_processed.arff`
- [ ] Confirm constructed columns, `_Ord` columns and report-only bands
- [ ] `uv run pytest tests/ui/test_transformation_page.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Tasks 6, 7

**Files likely touched:**
- `app_pages/data_preparation.py`
- `src/credit_score/artifacts.py`
- `tests/ui/test_transformation_page.py`

**Estimated scope:** S/M

---

## Checkpoint 4: Transformation

- [ ] Constructed attributes, ordinal mappings and report-only bands are correct
- [ ] `file_processed.arff` re-reads cleanly
- [ ] Human review before Task 9

---

## Task 9: Implement the A4 reduction engine

**Status:** [ ] Not started

**Description:** Add information-gain ranking and three feature-set modes (`all`, `domain`, `infogain`) with strict 10–15 feature validation for the exported reduced dataset.

**Acceptance criteria:**
- [ ] Information-gain ranking is fitted on the supplied training frame only and returns a deterministic ordered list.
- [ ] `all` returns every post-engineering feature except report-only bands; `domain` returns the documented 12–13 attributes; `infogain` returns top-k (default 12).
- [ ] Target is never selectable; all identifiers, including `Customer_ID`, are excluded from the feature matrix/ARFF.
- [ ] Reduced frame and selected-feature list are returned together for the UI and CLI.
- [ ] Tests cover ranking determinism, each of the three sets, and target exclusion.

**Verification:**
- [ ] `uv run pytest tests/unit/test_reduction.py -q`
- [ ] Confirm `infogain` selects 12 features and `all`/`domain` stay within 10–15 features
- [ ] `uv run ruff check .`

**Dependencies:** Task 7

**Files likely touched:**
- `src/credit_score/reduction.py`
- `src/credit_score/config.py`
- `tests/unit/test_reduction.py`

**Estimated scope:** M

---

## Task 10: Build the A4 Reduction tab and `file_reduced.arff` download

**Status:** [ ] Not started

**Description:** Deliver the A4 vertical slice with ranking display, three set options, reduced export and preview.

**Acceptance criteria:**
- [ ] A4 tab shows the info-gain ranking and the three set options; `infogain` top 12 is selected by default.
- [ ] Run writes `artifacts/reduced/file_reduced.arff` with 10–15 features plus `Credit_Score` and a manifest entry.
- [ ] Feature-set accuracy comparison runs later on Evaluation, not on the A4 tab.
- [ ] Page states that information-gain ranking is fitted once on the full labelled data (V1 limitation).
- [ ] First 20 reduced rows show all columns and download as a PNG.
- [ ] A4 is blocked until processed data exists.
- [ ] AppTest renders without exception.

**Verification:**
- [ ] `uv run streamlit run app.py`, select `infogain`, download and inspect the ARFF
- [ ] Confirm 10–15 feature columns plus target; no target-derived feature
- [ ] `uv run pytest tests/ui/test_reduction_page.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Tasks 8, 9

**Files likely touched:**
- `app_pages/data_preparation.py`
- `src/credit_score/artifacts.py`
- `tests/ui/test_reduction_page.py`

**Estimated scope:** S/M

---

## Checkpoint 5: Reduction

- [ ] `file_reduced.arff` has 10–15 features plus target
- [ ] All/domain/infogain sets are available; infogain top 12 is exported
- [ ] Human review before Phase 4

---

## Phase 4 — Modeling

## Task 11: Implement the J48 model and evaluation protocols

**Status:** [ ] Not started

**Description:** Add deterministic J48 construction and the required evaluation protocols, returning a stable `RunResult` contract for the metrics layer and UI.

**Acceptance criteria:**
- [ ] Model factory builds the J48-equivalent tree (entropy, `min_samples_leaf=2`).
- [ ] Protocols: stratified 10-fold, stratified 20-fold, random 70:30 and random 80:20.
- [ ] `RunResult` carries y-true, y-pred, class probabilities, fold IDs, model/protocol metadata and row counts.
- [ ] Class order is fixed (`Good`, `Poor`, `Standard` or documented equivalent) across all results.
- [ ] Repeated runs with seed 42 produce identical predictions.

**Verification:**
- [ ] `uv run pytest tests/unit/test_modeling.py -q`
- [ ] Assert identical predictions on rerun
- [ ] `uv run ruff check .`

**Dependencies:** Task 9

**Files likely touched:**
- `src/credit_score/modeling.py`
- `src/credit_score/config.py`
- `tests/unit/test_modeling.py`

**Estimated scope:** M

---

## Task 12: Implement WEKA-style metrics and result persistence

**Status:** [ ] Not started

**Description:** Turn `RunResult` into the WEKA-style report (accuracy, error rate, confusion matrix and per-class precision/recall/F-measure) and persist it deterministically.

**Acceptance criteria:**
- [ ] Computes accuracy, error rate, confusion matrix, and per-class precision, recall, F-measure and sensitivity/specificity.
- [ ] Produces run information, summary, detailed accuracy by class and confusion matrix structures matching the UI needs.
- [ ] Persists JSON keyed by data hash + model + protocol + seed; reloading returns identical values.
- [ ] Hand-computed fixture tests cover accuracy, error rate, precision, recall and F-measure.
- [ ] No metric is hard-coded outside the evaluation module.

**Verification:**
- [ ] `uv run pytest tests/unit/test_evaluation.py -q`
- [ ] Write a result JSON, reload it, and compare all metrics
- [ ] `uv run ruff check .`

**Dependencies:** Task 11

**Files likely touched:**
- `src/credit_score/evaluation.py`
- `src/credit_score/artifacts.py`
- `tests/unit/test_evaluation.py`

**Estimated scope:** M

---

## Task 13: Build the Modeling page with run panels and tree visualisers

**Status:** [ ] Not started

**Description:** Deliver the Modeling vertical slice: select dataset stage and protocol, run J48, inspect a WEKA-style panel and export the best trees.

**Acceptance criteria:**
- [ ] Page selects processed data, reduced data or a feature set (`all`/`domain`/`infogain`), plus a protocol; J48 is the only model; Run shows progress and persists results.
- [ ] A feature-set comparison runs J48 10-fold on `all`, `domain` and `infogain`.
- [ ] Result panel shows run information, summary metrics, detailed accuracy by class and confusion matrix; J48 is labeled "J48-equivalent".
- [ ] Best CV tree and best percentage-split tree render and download as PNGs; excessive depth is bounded and disclosed.
- [ ] The repeated-customer limitation is stated without producing a second set of results.
- [ ] Blocked state appears until the required dataset exists; AppTest renders without exception.

**Verification:**
- [ ] `uv run streamlit run app.py`, run J48 cv10/cv20/70:30/80:20
- [ ] Download both tree PNGs and confirm they open
- [ ] `uv run pytest tests/ui/test_modeling_page.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Tasks 10, 12

**Files likely touched:**
- `app_pages/modeling.py`
- `app.py`
- `src/credit_score/plots.py`
- `tests/ui/test_modeling_page.py`

**Estimated scope:** M

---

## Checkpoint 6: Modeling

- [ ] J48-equivalent matrix runs for 10/20-fold CV, 70:30 and 80:20
- [ ] Best CV and best split tree PNGs download
- [ ] Human review before Phase 5

---

## Phase 5 — Evaluation

## Task 14: Implement feature-set and processed-vs-reduced comparison, deltas and Excel export

**Status:** [ ] Not started

**Description:** Build the evaluation layer that compares the three feature sets and processed-vs-reduced results, computes deltas, generates evidence-based discussion bullets and writes the required Excel chart.

**Acceptance criteria:**
- [ ] Comparison table covers `all`, `domain` and `infogain` at 10-fold plus processed vs reduced results, and handles missing pairs gracefully.
- [ ] Delta table reports accuracy and error-rate deltas; the best feature set is reported from real results.
- [ ] Discussion bullets are generated from the computed numbers and contain no invented claims.
- [ ] `comparison.xlsx` contains the comparison data and an embedded chart via openpyxl.
- [ ] Tests cover matching, missing pairs, delta signs and workbook creation.

**Verification:**
- [ ] `uv run pytest tests/unit/test_evaluation_report.py -q`
- [ ] Open `comparison.xlsx` and confirm the chart and data sheet
- [ ] `uv run ruff check .`

**Dependencies:** Task 12

**Files likely touched:**
- `src/credit_score/evaluation.py`
- `tests/unit/test_evaluation_report.py`

**Estimated scope:** M

---

## Task 15: Build the Evaluation page with charts and XLSX download

**Status:** [ ] Not started

**Description:** Deliver the Evaluation vertical slice with the feature-set and processed-vs-reduced chart, delta table, confusion matrices, limitations note and Excel download.

**Acceptance criteria:**
- [ ] Page shows a grouped bar chart and table for the feature sets and processed vs reduced, plus accuracy/error-rate deltas.
- [ ] Confusion matrices for the best J48 result on both datasets render from persisted results.
- [ ] A short limitations note states that random splits may share customers and that grouped CV is outside V1.
- [ ] Discussion bullets cite the actual numbers.
- [ ] `comparison.xlsx` downloads and opens with its chart.
- [ ] Blocked state appears until results exist; AppTest renders without exception.

**Verification:**
- [ ] `uv run streamlit run app.py`, inspect the Evaluation page at 1920×1080
- [ ] Download and open `comparison.xlsx`
- [ ] `uv run pytest tests/ui/test_evaluation_page.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Tasks 13, 14

**Files likely touched:**
- `app_pages/evaluation.py`
- `app.py`
- `tests/ui/test_evaluation_page.py`

**Estimated scope:** M

---

## Checkpoint 7: Evaluation

- [ ] Processed-vs-reduced chart and delta table render from real results
- [ ] `comparison.xlsx` contains data and an embedded chart
- [ ] Human review before Phase 6

---

## Phase 6 — Deployment, reproducibility and QA

## Task 16: Build the Deployment page, model card and screenshot checklist

**Status:** [ ] Not started

**Description:** Deliver the final page: model card, artifact index and presentation/screenshot guidance, with no scoring or team roster.

**Acceptance criteria:**
- [ ] Model card states intended use, training data, feature list, target, accuracy, limitations, privacy handling, version and reproducibility commands.
- [ ] Model card states that J48 is the only model and that no serialized model file is produced.
- [ ] Model card repeats the **J48-equivalent, not WEKA output** caveat and links `docs/ml-caveats.md`.
- [ ] Page states that `ID`, `Customer_ID`, `Name` and `SSN` are excluded, and `test.csv` is not scored.
- [ ] Artifact index links every generated download.
- [ ] Presentation checklist maps each PDF task to a page/panel, screenshot-mode URL, 1920×1080 capture and watermark reminder.
- [ ] `docs/screenshots.md` contains the same checklist with capture instructions.
- [ ] AppTest renders without exception.

**Verification:**
- [ ] `uv run streamlit run app.py` and inspect the Deployment page
- [ ] Follow `docs/screenshots.md` for one PDF task end-to-end
- [ ] `uv run pytest tests/ui/test_deployment_page.py -q`
- [ ] `uv run ruff check .`

**Dependencies:** Task 15

**Files likely touched:**
- `app_pages/deployment.py`
- `app.py`
- `docs/screenshots.md`
- `docs/ml-caveats.md`
- `tests/ui/test_deployment_page.py`

**Estimated scope:** S/M

---

## Task 17: Implement the headless CLI pipeline and integration tests

**Status:** [ ] Not started

**Description:** Wire clean → transform → reduce → evaluate into the CLI, then prove the full pipeline, leakage guards and determinism on a fixture.

**Acceptance criteria:**
- [ ] `python -m credit_score.cli pipeline --stage all --seed 42` writes all three ARFFs, results JSON and manifest.
- [ ] `clean`, `transform`, `reduce` and `evaluate` subcommands work with the documented flags and return non-zero on failure.
- [ ] Integration tests on a 500-row fixture verify three readable ARFFs, a 10–15-feature reduced set and a complete manifest.
- [ ] Leakage tests verify no `ID`/`Customer_ID`/`SSN`/`Name` in artifacts or feature matrices.
- [ ] Determinism test verifies two seeded runs produce identical metrics/artifact hashes excluding timestamps.

**Verification:**
- [ ] `uv run python -m credit_score.cli pipeline --stage all --seed 42`
- [ ] `uv run pytest tests/integration -q`
- [ ] `uv run ruff check .`

**Dependencies:** Task 16

**Files likely touched:**
- `src/credit_score/cli.py`
- `pyproject.toml`
- `tests/integration/test_pipeline.py`
- `tests/integration/test_leakage.py`
- `tests/integration/test_determinism.py`

**Estimated scope:** M/L

---

## Task 18: Run screenshot/visual QA, performance checks and final acceptance

**Status:** [ ] Not started

**Description:** Final hardening pass: verify screenshot readiness on all six pages, run the full 100k pipeline, check performance and coverage, and record evidence for every spec success criterion.

**Acceptance criteria:**
- [ ] All six pages render at 1920×1080 in screenshot mode with no clipped required panels and the `GROUP_4` watermark visible.
- [ ] Cleaned/processed/reduced 20-row all-column PNGs are legible.
- [ ] Full 100k J48 matrix completes within the 10-minute budget; cached page load < 3 s; 20k preview < 60 s.
- [ ] `src/credit_score/` coverage ≥ 80%; all AppTests pass.
- [ ] Spec success criteria 1–16 are checked off with evidence (command output, artifact path or screenshot).
- [ ] `docs/ml-caveats.md`, the model card and the app labels agree; nothing claims the results are WEKA output.
- [ ] No `ID`/`Customer_ID`/`SSN`/`Name` appears in any generated artifact.
- [ ] No generated artifact or precomputed result is committed; the first pipeline run starts cold and computes locally.

**Verification:**
- [ ] `uv run pytest -q --cov=src/credit_score --cov-report=term-missing`
- [ ] `uv run ruff check .`
- [ ] `uv run python -m credit_score.cli pipeline --stage all --seed 42`
- [ ] `git status --porcelain` shows no generated artifacts
- [ ] Manual screenshot walkthrough of all six pages

**Dependencies:** Task 17

**Files likely touched:**
- `src/credit_score/screenshots.py`
- `tests/ui/test_screenshots.py`
- `README.md`
- `docs/screenshots.md`

**Estimated scope:** S/M

---

## Checkpoint 8: Complete

- [ ] All 16 spec success criteria are evidenced
- [ ] Full 100k pipeline completes within budget
- [ ] Coverage ≥ 80%, tests and lint clean
- [ ] Human review and approval before release
