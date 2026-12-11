# Implementation Plan: Credit Score Classification — CRISP-DM Explorer

Source spec: `SPEC.md` (revision 4)
Status: draft for review
Task list target: `tasks/todo.md` (default; no external tracker configured)
Standing Definition of Done: captured at the bottom of this plan

## Overview

Build the greenfield Streamlit app described in `SPEC.md`: six CRISP-DM pages over the Kaggle credit-score dataset, a reproducible Python pipeline that mirrors WEKA's information output, screenshot-ready panels, and downloadable ARFF/metrics/Excel artifacts. The codebase currently contains only the spec, README, PDF brief and two CSV files, so every component in this plan is new.

The plan is ordered bottom-up by dependency, but each page is delivered as a vertical slice: data/engine contract → UI panel → downloadable artifact → test. Engine-only tasks exist only where the same logic feeds multiple pages, and each carries contract tests.

## Architecture Decisions

1. **Artifacts are the stage contract.** Each stage consumes the previous stage's persisted output and writes an ARFF plus a JSON manifest entry. Pages render persisted outputs; Run buttons execute the same functions the CLI uses. This keeps UI and headless runs identical.
2. **Pure pipeline, thin pages.** All data and modelling logic lives in `src/credit_score/`; `app_pages/` only renders and wires widgets. No page computes metrics itself.
3. **One manifest schema.** `artifacts.py` records stage, input hash, parameters, seed, output paths, row/column counts and timestamp. Every cache key derives from data hash + parameters + seed, so stale results cannot be shown.
4. **J48-equivalent, not WEKA-identical.** J48 is the only model. It is `DecisionTreeClassifier(criterion="entropy", min_samples_leaf=2, random_state=42)`. Nominal features are ordinal-encoded as specified; the UI always labels it "J48-equivalent" and states parity limits. The plain-language caveat, glossary and viva notes live in `docs/ml-caveats.md` and are linked from the Deployment model card.
5. **Accuracy is the headline metric.** Stratified 10/20-fold CV and random 70:30/80:20 holdouts are the reported assignment results. Accuracy selects the best result; the confusion matrix and per-class precision/recall/F-measure explain it. Grouped CV and fold-wise preprocessing are outside V1 and documented as limitations.
6. **Screenshot-first layout.** Fixed light theme, wide layout, `?screenshot=1` clean mode, bordered/headed panels, and a 300 DPI PNG export for any 20-row table that cannot fit on screen.
7. **Full data by default, fast preview optional.** Reported results use all 100,000 rows. A 20k stratified preview toggle and cached artifacts keep the demo responsive.
8. **Shared utilities are built early.** `screenshots.py` (watermark/mode), `preview.py` (20-row PNGs), `plots.py` (reusable charts) and `artifacts.py` (persistence) are introduced with the first page that needs them and reused thereafter.
9. **Deterministic by construction.** Seed 42 is threaded through every split and model; results are persisted and compared in tests.
10. **Watermark is configuration.** `TEAM_WATERMARK = "GROUP_4"` in `config.py`; the same value is drawn on pages and exported PNGs.
11. **scikit-learn is the ML library.** The only classifier is scikit-learn 1.10's `DecisionTreeClassifier` (J48-equivalent), with `StratifiedKFold` for CV. No WEKA, Random Forest, Naive Bayes, KNN, TensorFlow, PyTorch, CatBoost or XGBoost in V1.
12. **Generated artifacts stay local.** `artifacts/` is gitignored; the app and CLI compute from cold on first use and cache locally. No precomputed results are committed.

## Dependency Graph

```
Task 1  Project scaffold + config + theme
  ├── Task 2  App shell + Business Understanding page
  └── Task 3  Data loading + profiling
        └── Task 4  Data Understanding page
              └── Task 5  ARFF I/O + cleaning engine
                    └── Task 6  A2 Cleaning tab
                          └── Task 7  Transformation engine
                                └── Task 8  A3 Transformation tab
                                      └── Task 9  Reduction engine
                                            └── Task 10 A4 Reduction tab
                                                  └── Task 11 Modeling engine
                                                        └── Task 12 Metrics + persistence
                                                              ├── Task 13 Modeling page
                                                              └── Task 14 Evaluation engine
                                                                    └── Task 15 Evaluation page
                                                                          └── Task 16 Deployment page
                                                                                └── Task 17 CLI + integration tests
                                                                                      └── Task 18 Screenshot/visual QA
```

Cross-cutting: Task 2's `screenshots.py` is used by every page; Task 4's `preview.py`/`plots.py` are reused by A2/A3/A4 and Evaluation; Task 6's `artifacts.py` is used by every later stage.

## Task List

### Phase 1: Foundation and first page

- [x] Task 1 — Scaffold the uv project, dependencies, config constants, theme and test harness
- [x] Task 2 — Build the app shell, watermark/screenshot mode and Business Understanding page

### Checkpoint 1: Foundation and Business Understanding
- [ ] `uv sync`, tests and lint pass
- [ ] App launches and Business Understanding renders with watermark
- [ ] Screenshot mode hides chrome and keeps content/watermark
- [ ] Human review before Phase 2

### Phase 2: Data Understanding

- [x] Task 3 — Implement data loading, sentinel parsing and profiling
- [ ] Task 4 — Build the Data Understanding page with WEKA-style profiles and preview PNG

### Checkpoint 2: Data Understanding
- [ ] Profile counts match the known 100k/28-column facts
- [ ] Missing/noise/outlier panels render
- [ ] 20-row raw preview PNG is legible
- [ ] Human review before Phase 3

### Phase 3: Data Preparation

- [ ] Task 5 — Implement ARFF I/O and the A2 cleaning engine
- [ ] Task 6 — Build the A2 Cleaning tab and `file_cleaned.arff` download

### Checkpoint 3: Cleaning
- [ ] `file_cleaned.arff` re-reads cleanly
- [ ] Decision log explains every treatment
- [ ] 20-row all-column preview works
- [ ] Human review before Task 7

- [ ] Task 7 — Implement the A3 transformation engine
- [ ] Task 8 — Build the A3 Transformation tab and `file_processed.arff` download

### Checkpoint 4: Transformation
- [ ] Constructed attributes, ordinal mappings and report-only bands are correct
- [ ] `file_processed.arff` re-reads cleanly
- [ ] Human review before Task 9

- [ ] Task 9 — Implement the A4 reduction engine
- [ ] Task 10 — Build the A4 Reduction tab and `file_reduced.arff` download

### Checkpoint 5: Reduction
- [ ] `file_reduced.arff` has 10–15 features plus target
- [ ] All/domain/infogain sets are available; infogain top 12 is exported
- [ ] Human review before Phase 4

### Phase 4: Modeling

- [ ] Task 11 — Implement the J48 model and evaluation protocols
- [ ] Task 12 — Implement WEKA-style metrics and result persistence
- [ ] Task 13 — Build the Modeling page with run panels and tree visualisers

### Checkpoint 6: Modeling
- [ ] J48-equivalent matrix runs for 10/20-fold CV, 70:30 and 80:20
- [ ] Best CV and best split tree PNGs download
- [ ] Human review before Phase 5

### Phase 5: Evaluation

- [ ] Task 14 — Implement feature-set and processed-vs-reduced comparison, deltas and Excel export
- [ ] Task 15 — Build the Evaluation page with charts, limitations note and XLSX download

### Checkpoint 7: Evaluation
- [ ] Feature-set and processed-vs-reduced charts and delta table render from real results
- [ ] `comparison.xlsx` contains data and an embedded chart
- [ ] Human review before Phase 6

### Phase 6: Deployment, reproducibility and QA

- [ ] Task 16 — Build the Deployment page, model card and screenshot checklist
- [ ] Task 17 — Implement the headless CLI pipeline and integration/leakage/determinism tests
- [ ] Task 18 — Run screenshot/visual QA, full-data performance checks and final acceptance

### Checkpoint 8: Complete
- [ ] All 16 spec success criteria are evidenced
- [ ] Full 100k pipeline completes within budget
- [ ] Coverage ≥ 80%, tests and lint clean
- [ ] Human review and approval before release

## Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Python 3.14 wheel gaps for pandas/scikit-learn | High | Dependency resolution was verified; Task 1 locks versions with `uv.lock`; fall back only with approval |
| Full 100k J48 matrix is slow on first run | Medium | Cache every run; 20k preview toggle; warm the local cache before presenting (never committed) |
| Cold first run delays the demo | Medium | Presenter runs `pipeline --stage all` once before presenting; cache stays local and gitignored |
| Repeated customer rows leak across random folds | Medium | Documented as a V1 limitation in the model card and `docs/ml-caveats.md`; grouped CV is outside the syllabus scope |
| 28-column preview is unreadable in a screenshot | Medium | Dedicated 300 DPI PNG renderer with small font, fixed width, watermark; verify at 1920×1080 |
| Streamlit CSS selectors change between versions | Medium | Pin Streamlit 1.68; centralize selectors in `screenshots.py`; screenshot-mode tests |
| ARFF nominal/ordinal type mismatch | Medium | Round-trip read/write tests for every export; declare types explicitly |
| Information-gain selection uses the full labelled set | Medium | Documented as a V1 limitation; strict fold-wise ranking is outside the syllabus scope |
| Shared files (`app.py`, `data_preparation.py`, `artifacts.py`) cause conflicts | Medium | Sequence page registration and artifact-schema changes; define manifest fields in Task 6 before later stages depend on them |
| Scope growth from optional PDF features | Medium | Deferred list in `SPEC.md`; new ideas go to a delta spec, not this plan |

## Parallelization Opportunities

- **Safe after Task 5:** Task 6 (A2 UI) and Task 7 (A3 engine) can progress in parallel once the cleaning output contract is fixed.
- **Safe after Task 12:** Task 14 (Evaluation engine) and Task 16 (Deployment docs) can progress in parallel once result JSON is stable.
- **Must be sequential:** Task 3 → 5 → 7 → 9 → 11 → 14; each stage consumes the previous artifact.
- **Needs coordination:** `app.py` page registration, `app_pages/data_preparation.py` tab additions, and the `artifacts.py` manifest schema.

## Definition of Done

Every task, in addition to its own acceptance criteria, must clear this standing bar:

- **Correctness:** acceptance criteria met; behavior verified at runtime; new tests fail without the change and pass with it; no regressions; edge/error paths handled.
- **Quality:** intent-revealing names and structure; no duplicated business logic; no dead/debug code; changes scoped to the task; lint and format pass.
- **Integration:** works with the rest of the app and pipeline; config and artifact-schema changes accounted for; no broken public interfaces.
- **Documentation:** user-facing behavior and public functions documented; decisions worth preserving recorded; docs describe current state, not change history.
- **Ship-readiness:** privacy/security reviewed (no `ID`/`Customer_ID`/`SSN`/`Name` leakage); critical paths observable through manifest/run logs; human review before merge.

## Resolved Decisions

- **Version control:** Task 1 initializes git and creates the initial commit with the scaffold and existing project assets. Generated `artifacts/` stays gitignored.
- **Generated artifacts:** local only under `artifacts/`; nothing generated is committed.
- **Cold start:** no precomputed demo results. The app and CLI compute from cold on first use, then cache locally.
- **ML library:** scikit-learn 1.10 `DecisionTreeClassifier` only; pandas/NumPy for data; Plotly/Matplotlib for charts.
- **Model choice:** J48 only; no Random Forest, Naive Bayes or IBk comparison.
- **Metric:** accuracy primary; error rate, confusion matrix and per-class precision/recall/F-measure as support.
- **Evaluation scope:** 10/20-fold stratified CV and random 70:30/80:20 holdouts; no grouped CV, no fold-wise preprocessing.
- **Reduced export:** `infogain` top 12 is `file_reduced.arff`; the three feature sets are compared later on Evaluation.
- **Model export:** no joblib/PMML/ONNX file; model card, code and tree image are the evidence.
