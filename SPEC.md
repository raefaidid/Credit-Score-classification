# Spec: Credit Score Classification — CRISP-DM Explorer — V1

Status: draft for review (revision 4)
Date: 2026-12-11
Requirements source: `20264 ITS665_ISP565_GROUP PROJECT OCT26-1.pdf`
Dataset source: `README.md` → https://www.kaggle.com/datasets/parisrohan/credit-score-classification

**Revision 3 changes:** watermark set to `GROUP_4`; related-work article adopted with its dataset-description mismatch caveat; clean screenshot framing confirmed; payment ordinal direction confirmed.

**Revision 4 changes:** J48 is the only model; accuracy is the headline metric; grouped CV and fold-wise preprocessing removed as out-of-syllabus; normalisation reviewed but not applied; custom feature set removed; serialized model export removed; `infogain` top 12 is the exported reduced set and feature-set comparison lives on Evaluation; `GLOSSARY.md` added.

## Objective

Build a locally run Streamlit application that walks a reviewer through the six CRISP-DM phases for the Kaggle credit-score dataset, reproduces every PDF task (A1–A4 and B) in Python, and presents the results in a layout complete enough to be screenshotted directly into the group's presentation slides.

The app is the evidence source. There is no WEKA hand-off and no WEKA runtime dependency. Each required result appears in a stable, labelled panel that can be captured at presentation resolution, with the team watermark visible.

**Users**
- **Group members** — produce, inspect and demo the required deliverables, and capture screenshots for slides.
- **Lecturer / marker** — trace each PDF requirement to a page, a metric and a visible result.
- **Teammates** — reproduce all reported results from a clean checkout with two commands.

**Problem framing**
Multi-class classification: predict `Credit_Score` ∈ {`Good`, `Standard`, `Poor`} from monthly customer financial and behavioural records. `data/train.csv` is labelled and used for all work; `data/test.csv` is unlabelled and is not used for training or scoring in V1.

**Scope check (Phase 0)**
This request is one capability: a single sequential analysis pipeline with one dataset, one consumer and six presentation stages. No stage can ship or be replaced independently. No capability map is needed; this spec covers the whole app.

**What success looks like**
A marker can open the app, follow the six pages in order, and see every PDF task answered with real computed output, a downloadable artifact and a screenshot-ready panel. A teammate can regenerate the same artifacts headlessly and get identical results.

## Dataset Source and Description

From the Kaggle dataset page (retrieved via the public dataset metadata API):

> **Problem Statement**
> You are working as a data scientist in a global finance company. Over the years, the company has collected basic bank details and gathered a lot of credit-related information. The management wants to build an intelligent system to segregate the people into credit score brackets to reduce the manual efforts.
>
> **Task**
> Given a person's credit-related information, build a machine learning model that can classify the credit score.

| Metadata | Value |
|---|---|
| Title | Credit score classification |
| Creator | Rohan Paris |
| Last updated | 2022-06-22 |
| License | CC0: Public Domain |
| Size | ~46.5 MB |
| Engagement | ~334k views, ~63k downloads (at retrieval) |

The app's Business Understanding page must present this description, the dataset citation and the Kaggle URL.

### Related Work (chosen article)

> Yan, C., Zhang, X., & Shen, J. (2025). Credit Score Classification Using Advanced Machine Learning: A Comprehensive Approach. *Journal of Software Engineering and Applications*, 18(3), 98–112. https://doi.org/10.4236/jsea.2025.183007

The app presents this paper as related work on credit-score classification (CatBoost, domain feature engineering, SMOTE and SHAP). It is **not** a source of dataset facts. Section 3.7.1 of the paper lists 12 indicators — Monthly Debt, Years of Credit History, Number of Open Accounts, Number of Credit Problems, Bankruptcies — that are not columns in the 28-column Kaggle file. The paper cites this Kaggle dataset but describes a different feature set, so the app must state that mismatch and must derive every dataset fact from the actual CSV profile.

## Dataset Facts (verified 2026-12-11)

| Fact | Value |
|---|---|
| Labelled training set | `data/train.csv` — 100,000 rows × 28 columns |
| Unlabelled test set | `data/test.csv` — 50,000 rows × 27 columns, no `Credit_Score` |
| Target | `Credit_Score`: Standard 53.17%, Poor 28.99%, Good 17.83% |
| Customer structure | 12,500 customers × 8 monthly rows each; rows are not independent |
| Missing encoding | blanks, `NA`, `_`, and `_______` across numeric and nominal columns |
| Worst missingness | `Credit_Mix` 20.2%, `Monthly_Inhand_Salary` 15.0%, `Type_of_Loan` 11.4%, `Credit_History_Age` 9.0% |
| Noise / impossible values | `Age` −500…8698, `Num_Bank_Accounts` −1…1798, `Interest_Rate` 1…5797, `Num_of_Loan` −100…1496, `Occupation` `_______`, `Payment_of_Min_Amount` `NM` |
| Identifiers | `ID`, `Customer_ID`, `Name`, `SSN`; all four are dropped before modelling |
| Top-level IDs | 28 attributes including the class label, satisfying the 20–30 requirement |

## Tech Stack

| Concern | Choice |
|---|---|
| Language | Python 3.14 (verified available) |
| Environment / deps | `uv` + `pyproject.toml` + committed `uv.lock` |
| App | Streamlit 1.68 with `st.navigation`, wide layout, fixed theme |
| Data | pandas 3.1, NumPy (transitive) |
| Modelling | scikit-learn 1.10 (`DecisionTreeClassifier`, `StratifiedKFold`) |
| Charts | Plotly 7.2 for interactive charts; Matplotlib for exported tree and preview PNGs |
| ARFF I/O | `liac-arff` 2.5 with a validation round-trip |
| Excel export | `openpyxl` 3.1 |
| Tests / lint | pytest + `pytest-cov`, ruff |
| WEKA | Not used at runtime. The app displays WEKA-equivalent filter labels for presentation, but all results are generated in Python |

**Information parity, not visual mimicry.** The app reproduces the *information* a WEKA Explorer screenshot would show — relation metadata, attribute statistics, preprocessing logs, classifier run information, summary metrics, detailed accuracy by class, confusion matrix and tree visualisation — in a clean Streamlit layout. It does not clone WEKA's UI.

| App stage | WEKA-equivalent label shown in the app |
|---|---|
| Parse blanks / `NA` / `_` / `_______` to missing | ARFF missing marker `?` |
| Drop identifier columns | `Remove` |
| Impute missing values | `ReplaceMissingValues` (mean numeric, mode nominal) |
| Cap outliers | Custom documented step; no direct WEKA filter |
| Ordinal-encode `Credit_Mix` / `Payment_of_Min_Amount` | Custom ordinal mapping; mapping is documented in the UI |
| Normalise numerics | Reviewed, not applied: J48 is invariant to monotone scaling |
| Discretise attributes | `Discretize -B <bins> -M` (equal-frequency) |
| Construct attributes | `AddExpression -N <name> -E "<expression>"` |
| Rank / select attributes | `AttributeSelection -E InfoGainAttributeEval -S "Ranker -N 12"` |
| Primary classifier | `J48 -C 0.25 -M 2` (J48-equivalent in scikit-learn) |
| 10- / 20-fold CV | `-x 10`, `-x 20` |
| Percentage split | `-split-percentage 70` and `-split-percentage 80` |
| Grouped CV by customer | Not used in V1; limitation documented |

### Known ML Caveats (presentation-critical)

1. **J48-equivalent, not WEKA J48.** The primary tree is scikit-learn's entropy-based `DecisionTreeClassifier`, not WEKA's J48. Results are Python results and must never be presented as WEKA output.
2. **Nominal encoding changes the tree.** WEKA J48 splits nominal attributes natively; scikit-learn requires one-hot or ordinal encoding. Candidate splits, tree shape and exact metrics can therefore differ. The app labels the model "J48-equivalent" and states this limit.
3. **Random folds share customers.** Eight monthly rows per customer mean random CV can put the same customer in train and test. Grouped CV is outside the V1 syllabus scope; the app states this as a limitation rather than reporting a second set of results.
4. **Feature selection uses the full labelled set.** Information-gain ranking is fitted once on the full labelled data, matching the WEKA workflow. Strict fold-wise selection is outside V1; the app states this as a limitation.
5. **Ordinal encoding imposes order.** `Credit_Mix` and `Payment_of_Min_Amount` are encoded as ordered integers for modelling; this is not an interval scale and must be explained in the mapping table.
6. **Normalisation is not applied.** J48 is invariant to monotone scaling, so min–max normalisation is reviewed in A3 but not applied. The app records the rationale instead of scaling the data.

The plain-language explainer, glossary and viva prompts live in `docs/ml-caveats.md`. The Deployment model card must link that document and repeat the one-line caveat.

## Functional Requirements

### App shell and presentation

- `st.navigation` exposes exactly six pages in CRISP-DM order: Business Understanding, Data Understanding, Data Preparation, Modeling, Evaluation, Deployment.
- `st.set_page_config(layout="wide")` plus a fixed light theme in `.streamlit/config.toml` for consistent screenshots.
- **Team watermark:** a fixed, semi-transparent watermark renders on every page and on every exported PNG. Text comes from one config constant, default `GROUP_4`.
- **Screenshot mode:** adding `?screenshot=1` to any page URL hides the sidebar, Streamlit toolbar/header/footer, padding and animations, leaving only the page content and watermark. A small "Exit screenshot mode" link is shown. Page navigation in screenshot mode works via direct page URLs. This clean framing is the confirmed default for slides.
- Sidebar shows dataset identity, current stage status, random seed (default `42`), the full-data / 20k quick-preview toggle, and a "Screenshot mode" link.
- Stages are **guided, run per stage**: each page explains the method, previews what is available, and has an explicit Run button. No expensive computation starts on page load.
- Each stage persists results to `artifacts/` and caches by a key covering data hash, seed, feature set and protocol. Re-running with unchanged inputs must not recompute.
- Blocked stages are disabled with an explanatory message, not an exception (e.g. Modeling before cleaned data exists).
- Long runs use `st.status` / progress indicators, with per-fold progress where applicable.
- Every displayed number must originate from a pipeline output or a persisted metrics file; no hard-coded metrics in page code.
- Every required result sits in a bordered, headed panel (e.g. "A2.6 — Cleaned dataset: first 20 rows, all columns") so a screenshot captures a complete unit of evidence.
- Data previews show the requested **first 20 rows with all columns** for cleaned, processed and reduced datasets, in two forms: an interactive table and a high-resolution PNG export (300 DPI) rendered with a readable small font and the watermark.

### Page 1 — Business Understanding

- Kaggle problem statement and task, quoted from the dataset page, plus creator, year, license and URL.
- Project objectives, target users and classification framing.
- CRISP-DM process diagram with the A1 → A2 → A3 → A4 → B flow.
- Related work section for Yan et al. (2025) with full citation, a 2–3 bullet summary and the explicit caveat that the paper's 12-indicator dataset description does not match this 28-column CSV. The paper is related work only; all dataset facts come from the CSV profile.
- Project success criteria, including accuracy and the feature-set comparison goal.
- Group identity is handled in the slides, not the app; only the configurable watermark appears here.

### Page 2 — Data Understanding (A1, A2.1, A2.2)

Layout mirrors the information density of the WEKA Preprocess panel:

- **Current relation block:** relation name, instances, attributes, class attribute, missing cells.
- **Attribute list table:** No., Name, Type, Missing count/%, Distinct, Unique — for all 28 attributes.
- **Selected-attribute panel:** for numeric attributes, count, mean, min, max, standard deviation, missing; for nominal attributes, every value and its count, including sentinel strings.
- **Numeric profile table** for all numeric attributes (PDF A2.1).
- **Nominal profile table** for all nominal attributes (PDF A2.2).
- Missing-value heatmap/table by column, separating true nulls from sentinel strings.
- Noise and outlier evidence: impossible-range table, duplicate-row count, boxplots and histograms (PDF A2.4, A2.5).
- Class-distribution chart and per-customer row-count distribution.
- Raw data 20-row preview with all columns and a PNG export.

### Page 3 — Data Preparation (A2, A3, A4)

Three internal tabs, each independently runnable. Each tab ends with its required 20-row, all-column preview and PNG export.

**A2 Cleaning**
- Drop `ID`, `Customer_ID`, `Name` and `SSN`; none of them is a model feature.
- Parse sentinel values (`""`, `NA`, `_`, `_______`) as missing.
- Apply documented domain rules, e.g. `Age` 18–100, `Num_Bank_Accounts` 0–20, `Num_Credit_Card` 0–20, `Interest_Rate` 0–50, `Num_of_Loan` 0–20, `Delay_from_due_date` 0–90, `Num_of_Delayed_Payment` 0–50, `Annual_Income` > 0, `Outstanding_Debt` ≥ 0, `Credit_Utilization_Ratio` 0–100. Full rules live in `config.py`.
- Parse `Credit_History_Age` ("22 Years and 1 Months") into integer months.
- Impute with the WEKA `ReplaceMissingValues` equivalent: mean for numeric, mode for nominal. Record the rationale (fidelity to WEKA semantics) and the rejected alternative (median) in the decision log.
- Treat `Occupation` `_______` as missing; treat `Payment_of_Min_Amount` `NM` as missing before encoding.
- Remove exact duplicate rows.
- Detect outliers with IQR fences (1.5 × IQR) and z-scores (|z| > 3); winsorise continuous features at the 1st/99th percentile rather than deleting rows, preserving sample size.
- Show a decision log table: issue, affected attributes, count, treatment, WEKA-equivalent label, reason.
- Export `file_cleaned.arff`, validate by re-reading it, and display the first 20 rows with all columns.

**A3 Transformation**
- **Attribute construction** (`AddExpression` equivalent): `Debt_to_Income = Outstanding_Debt / Annual_Income`, `EMI_to_Income = Total_EMI_per_month / Monthly_Inhand_Salary`, `Total_Accounts = Num_Bank_Accounts + Num_Credit_Card`, with zero-safe denominators and documented missing propagation.
- **Ordinal encoding step** (explicit and documented in the UI):
  - `Credit_Mix`: `Bad` → 0, `Standard` → 1, `Good` → 2, stored as `Credit_Mix_Ord`.
  - `Payment_of_Min_Amount`: `No` → 0, `Yes` → 1, stored as `Payment_of_Min_Amount_Ord`; `NM` is treated as missing and imputed before encoding.
  - Missing values are imputed with the mode before encoding.
  - The app displays the mapping table and states that the encoding imposes an order for modelling; it is not an interval scale.
  - Original nominal columns are replaced by the encoded numeric columns in the processed dataset.
- **Discretisation** (`Discretize` equivalent): `Age` into 4 equal-frequency bands and `Credit_History_Age` into 3 bands, appended as `Age_Band` and `Credit_History_Band`; raw continuous versions remain available.
- **Normalisation:** reviewed but not applied. J48 is invariant to monotone scaling, so min–max normalisation is unnecessary; A3 records this decision and rationale.
- Show a transformation log: attribute, operation, WEKA-equivalent label, options, before/after summary.
- Export `file_processed.arff`, validate it, and display the first 20 rows with all columns.

**A4 Reduction**
- Offer three preset feature sets:
  - `all` — every post-engineering feature except report-only bands (comparison baseline, may exceed 15).
  - `domain` — 12–13 curated attributes spanning income, debt, utilisation, payment behaviour and credit history.
  - `infogain` — top 12 by information gain (`InfoGainAttributeEval` + `Ranker` equivalent).
- Export `infogain` top 12 as the default reduced dataset. The three sets are compared with J48 at 10-fold later on the Evaluation page (A4.2).
- The exported `file_reduced.arff` must contain **10–15 features plus the target**.
- Information-gain ranking is fitted once on the full labelled data, matching the WEKA workflow. Strict fold-wise ranking is outside V1 and is stated as a limitation.
- Show the ranking table, the selected feature list and the first 20 rows.
- Export `file_reduced.arff` and validate it.

### Page 4 — Modeling (B.2, B.3, B.5)

- **Primary model:** J48-equivalent, `DecisionTreeClassifier(criterion="entropy", min_samples_leaf=2, random_state=42)`.
- **Required J48 matrix:** stratified 10-fold CV, stratified 20-fold CV, random 70:30 holdout and random 80:20 holdout.
- **WEKA-style run panel** for each selected result:
  - Run information: scheme, relation, instances, attributes, test mode, seed.
  - Summary: correctly/incorrectly classified instances, accuracy and error rate.
  - Detailed accuracy by class: precision, recall, F-measure and recognition rate (sensitivity), with per-class totals.
  - Confusion matrix.
- Metrics: accuracy (primary), error rate, confusion matrix, per-class precision, recall, F-measure and sensitivity/specificity. No Kappa, MAE/RMSE, RAE/RRSE, MCC or ROC/PRC in V1.
- Random splits are the assignment results. The repeated-customer limitation is stated in the model card and `docs/ml-caveats.md`; no grouped-CV results are produced in V1.
- Tree visualiser: render the best J48 CV tree and the best J48 percentage-split tree by accuracy with `plot_tree`; provide PNG downloads. If depth is excessive, show a bounded-depth view and state the bound.
- Results persist to `artifacts/results/` and reload on revisit.

### Page 5 — Evaluation (B.6)

- Processed-vs-reduced and feature-set comparison table plus a grouped bar chart for the J48 protocols that were run.
- Delta table (reduced − processed) with accuracy and error-rate deltas.
- Confusion matrices for the best J48 result on processed and reduced data.
- A short limitations note: random splits may share customers across folds; grouped CV is outside V1.
- Excel export (`comparison.xlsx`) containing the chart data and an embedded chart, satisfying the PDF's Excel-graph requirement.
- Auto-generated discussion bullets that cite the computed numbers; no invented conclusions.
- Each chart and table is wrapped in a screenshot-ready panel with a heading and watermark.

### Page 6 — Deployment

- **Model card only** (per decision): intended use, training data, feature list, target, best metrics, limitations, privacy handling, version and reproducibility commands.
- State explicitly that `ID`, `Customer_ID`, `Name` and `SSN` are excluded, and that the unlabelled `test.csv` is not scored in V1.
- Artifact index with links to all generated downloads.
- **Presentation checklist:** which page/panel to screenshot for each PDF task, the screenshot-mode URL, recommended 1920×1080 capture, and a reminder that the watermark is part of the evidence. The checklist also lives in `docs/screenshots.md`.
- No WEKA hand-off, no batch scoring and no team roster; member information belongs in the slides.

## Commands

```bash
# Environment
uv sync

# App
uv run streamlit run app.py

# Screenshot mode (append to any page URL)
# http://localhost:8501/?screenshot=1

# Full headless regeneration (cleaned → processed → reduced → results → exports)
uv run python -m credit_score.cli pipeline --stage all --seed 42

# Single stages
uv run python -m credit_score.cli clean --out artifacts/cleaned/file_cleaned.arff
uv run python -m credit_score.cli transform --out artifacts/processed/file_processed.arff
uv run python -m credit_score.cli reduce --set infogain --k 12 --out artifacts/reduced/file_reduced.arff
uv run python -m credit_score.cli evaluate --protocol cv10 --models j48,rf,nb,ibk

# Tests
uv run pytest -q --cov=src/credit_score --cov-report=term-missing

# Lint / format
uv run ruff check . --fix
uv run ruff format .
```

## Project Structure

```
app.py                          # Streamlit entry point, st.navigation, global config
app_pages/                      # One module per CRISP-DM page (UI only)
  business_understanding.py
  data_understanding.py
  data_preparation.py
  modeling.py
  evaluation.py
  deployment.py
src/credit_score/               # All business logic; pages import from here
  config.py                     # Paths, seeds, domain rules, feature sets, watermark, WEKA labels
  data.py                       # Loading, sentinel parsing, schema checks
  cleaning.py                   # A2 cleaning
  transformation.py             # A3 construction, ordinal encoding, discretisation
  reduction.py                  # A4 feature ranking and selection
  modeling.py                   # J48-equivalent model and CV/split protocols
  evaluation.py                 # Metrics, WEKA-style summary, comparison tables, deltas
  arff_io.py                    # ARFF export plus round-trip validation
  preview.py                    # 20-row all-column PNG rendering
  plots.py                      # Reusable Plotly/Matplotlib figures
  screenshots.py               # Screenshot-mode helpers and watermark CSS
  artifacts.py                  # Persistence, cache keys, artifact manifest
  cli.py                        # Headless pipeline entry point
artifacts/                      # Generated, not hand-edited
  cleaned/file_cleaned.arff
  processed/file_processed.arff
  reduced/file_reduced.arff
  results/*.json
  figures/*.png
  previews/*.png
  reports/comparison.xlsx
  manifest.json
data/                           # Read-only source CSVs
tests/                          # Unit, integration and AppTest smoke tests
docs/screenshots.md             # Screenshot checklist for the slides
.streamlit/config.toml          # Fixed theme and minimal toolbar
pyproject.toml
uv.lock
SPEC.md
```

## Code Style

Pandas operations are pure functions in `src/credit_score/`; page modules only render. Use type hints, frozen dataclasses for reports/params, explicit column lists, and no hidden global state. Seed every stochastic step. Line length 100, enforced by ruff.

```python
from dataclasses import dataclass

import pandas as pd

from credit_score.config import SENTINELS


@dataclass(frozen=True)
class CleaningReport:
    rows_in: int
    rows_out: int
    dropped_columns: tuple[str, ...]
    missing_replaced: int


def parse_sentinels(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Replace WEKA-style missing placeholders with real nulls."""
    cleaned = frame.copy()
    for column in columns:
        cleaned[column] = cleaned[column].replace(list(SENTINELS), pd.NA)
    return cleaned
```

Conventions:
- `snake_case` functions/variables, `PascalCase` dataclasses, `UPPER_SNAKE` constants.
- No magic numbers in pages; all thresholds, feature sets, watermark text and mappings live in `config.py`.
- Functions that mutate data return a new frame; never mutate `data/*.csv` or another module's frame in place.
- Every transformation function carries a docstring naming its WEKA-equivalent label.
- Every screenshot panel uses a stable heading and a bordered container so captures are repeatable.
- Error messages state the expected path or condition and the corrective action.

## Testing Strategy

| Level | Scope | Location |
|---|---|---|
| Unit | Sentinel parsing, domain rules, age parsing, imputation, ratio construction (zero-safe), ordinal mappings, discretisation edges, metric math, ARFF round-trip | `tests/unit/` |
| Integration | Full pipeline on a 500-row fixture; three ARFFs produced and re-readable; manifest written; reduced set is 10–15 features + target | `tests/integration/` |
| Leakage guards | `ID`, `Customer_ID`, `SSN` and `Name` never in features or artifacts; target never used in preprocessing | `tests/integration/test_leakage.py` |
| Determinism | Two runs with seed 42 produce identical metrics and artifact hashes (excluding timestamps) | `tests/integration/test_determinism.py` |
| Screenshots | Screenshot mode toggles the expected CSS/query state; 20-row PNG export returns a valid image with all columns; watermark constant is present on every page | `tests/ui/test_screenshots.py` |
| UI smoke | `streamlit.testing.v1.AppTest` renders all six pages with `CREDIT_SCORE_SAMPLE_ROWS=500`; asserts no exception and key widgets exist | `tests/ui/` |

- Coverage: **≥ 80% line coverage for `src/credit_score/`**; page modules are covered by smoke tests rather than line coverage.
- Accuracy, error rate, precision, recall, F-measure and confusion-matrix values are unit-tested against hand-computed fixtures.
- Every bug fix gets a regression test before the fix.
- Performance budget (not a correctness gate): cached page load < 3 s; full J48 matrix < 10 min on the development machine; 20k quick preview keeps interactive runs under 60 s.

## Boundaries

**Always do**
- Run `uv run pytest -q` and `uv run ruff check .` before considering work complete.
- Use the fixed default seed (`42`); expose it in the sidebar but record it with every result.
- Validate every ARFF by re-reading it before offering the download.
- Show the first 20 rows with all columns for cleaned, processed and reduced datasets, including the PNG export.
- Keep the watermark visible on every page and exported image; read its text from `config.py`.
- Label the Python classifier as "J48-equivalent" and state parity limits.
- Keep `data/*.csv` read-only and keep all identifiers out of the feature matrix.
- Surface the WEKA-equivalent label and options for every preparation step.

**Ask first**
- Adding a dependency outside the pinned stack.
- Changing the target definition, class labels or class weighting.
- Changing folds, split ratios, seed or evaluation protocol after results are reported.
- Changing an ordinal mapping or its direction after results are generated.
- Deleting rows instead of winsorising, or changing domain-validity rules.
- Changing the watermark text, theme or screenshot-mode layout.
- Committing generated artifacts larger than 5 MB or any binary model file.
- Adding public hosting, authentication, telemetry or external services.
- Changing a feature set after the comparison has been generated.

**Never do**
- Commit or render `ID`, `Customer_ID`, `SSN`, `Name` or raw customer identifiers in artifacts, charts, previews or reports.
- Fabricate citations, screenshots or results, or present Python metrics as WEKA output.
- Edit, overwrite or "clean in place" `data/train.csv` or `data/test.csv`.
- Use `Credit_Score` or any label-derived value as an input feature.
- Hard-code metrics into pages; all numbers come from pipeline outputs.
- Delete, skip or weaken failing tests to reach green.
- Score or claim performance on the unlabelled `test.csv`.
- Claim the app is a WEKA clone or that screenshots are WEKA screenshots.

## Success Criteria

1. `uv sync && uv run streamlit run app.py` launches on Python 3.14 and all six pages render with the full 100k dataset without an uncaught exception.
2. `uv run python -m credit_score.cli pipeline --stage all --seed 42` regenerates all three ARFFs, the metrics results and the manifest from a clean checkout; a second run is deterministic.
3. Cleaned data contains zero sentinel strings in modelled columns; `ID`, `Customer_ID`, `Name` and `SSN` are absent; every domain-rule violation is either treated or documented in the decision log.
4. Data Understanding shows relation metadata, a 28-attribute profile table, numeric count/mean/min/max/std, and nominal value counts including missing values.
5. Processed data includes the three constructed attributes, the two ordinal encodings with a visible mapping table, and report-only discretised bands; normalisation is recorded as reviewed but not applied.
6. Reduced data contains 10–15 features plus `Credit_Score`; `infogain` top 12 is the exported set, and `all`, `domain` and `infogain` are compared with J48 at 10-fold on Evaluation.
7. J48-equivalent results exist for stratified 10-fold CV, stratified 20-fold CV, 70:30 holdout and 80:20 holdout.
8. Each selected result shows a WEKA-style run panel with accuracy, error rate, per-class precision/recall/F-measure and a confusion matrix.
9. Tree PNGs are downloadable for the best CV result and the best percentage-split result.
10. Evaluation shows feature-set and processed-vs-reduced charts, a delta table and an Excel export with embedded chart data.
11. Downloads work for `file_cleaned.arff`, `file_processed.arff`, `file_reduced.arff`, metrics CSV, `comparison.xlsx`, tree PNGs and all 20-row preview PNGs.
12. `uv run pytest -q` passes; `src/credit_score/` coverage is ≥ 80%; all six pages pass AppTest smoke tests.
13. An automated scan finds no `ID`, `Customer_ID`, `SSN` or `Name` values in any generated artifact.
14. Screenshot mode hides the sidebar, toolbar and footer, uses the wide layout, and leaves every required panel visible with the watermark; the 20-row all-column preview is downloadable as a legible PNG for cleaned, processed and reduced data.
15. The watermark is `GROUP_4` by default, is configurable in one place, and appears on every page and exported PNG.
16. `docs/screenshots.md` maps each PDF evidence requirement to a page/panel and capture instruction.

## PDF Traceability

| PDF task | App location | Screenshot / artifact evidence |
|---|---|---|
| A1.1 dataset selection | Business Understanding | Dataset source and size table |
| A1.2 problem, data, article | Business Understanding | Kaggle problem statement, dataset card, Yan et al. citation and mismatch caveat |
| A1.3 classification only | Modeling | J48-equivalent tree |
| A2.1 numeric mean/min/max/std | Data Understanding | Numeric profile table |
| A2.2 nominal values and counts | Data Understanding | Nominal profile table |
| A2.3 missing values and filter rationale | Data Preparation → Cleaning | Decision log, imputation rationale |
| A2.4 noise investigation | Data Preparation → Cleaning | Noise table, duplicate count |
| A2.5 outlier investigation | Data Preparation → Cleaning | IQR/z-score evidence, winsorising rule |
| A2.6 `file-cleaned.arff` + 20 rows | Data Preparation → Cleaning | `file_cleaned.arff`, live 20-row table, PNG |
| A3.1 normalisation and justification | Data Preparation → Transformation | Reviewed, not applied; J48 invariance rationale |
| A3.2 discretisation | Data Preparation → Transformation | Report-only Age and credit-history bands |
| A3.3 attribute construction | Data Preparation → Transformation | Three constructed attributes |
| A3.4 other transformations | Data Preparation → Transformation | Ordinal encoding mapping and transformation log |
| A3.5 `file_processed.arff` + 20 rows | Data Preparation → Transformation | `file_processed.arff`, live 20-row table, PNG |
| A4.1 reduced dataset explanation | Data Preparation → Reduction | Ranking and selected list |
| A4.2 compare several feature sets | Data Preparation + Evaluation | Three sets compared; infogain exported |
| A4.3 `file_reduced.arff` + 20 rows | Data Preparation → Reduction | `file_reduced.arff`, live 20-row table, PNG |
| B.2 CV 10/20 and splits 70:30/80:20 | Modeling | WEKA-style result panels for every protocol |
| B.3 tree visualiser of best results | Modeling | Two downloadable tree PNGs |
| B.4 reduction method | Data Preparation → Reduction | Info-gain Ranker explanation |
| B.5 repeat on reduced data | Modeling / Evaluation | Reduced metrics |
| B.6 processed vs reduced Excel graph | Evaluation | `comparison.xlsx` with chart |
| Submission: datasets and evidence | Deployment | Artifact index, model card, screenshot checklist |

## Out of Scope (Deferred)

- **WEKA execution, GUI automation and screenshot generation** — the app's own screenshots are the evidence; no WEKA hand-off document.
- **Pixel-identical WEKA UI clone** — information parity only.
- **Public hosting / Streamlit Community Cloud** — app runs locally in V1.
- **Scoring the unlabelled `test.csv`** — Deployment is model card only per decision.
- **Clustering (optional PDF track)** — classification only.
- **Hyper-parameter search / AutoML** — fixed documented defaults; a V2 candidate.
- **Report prose and slide-deck generation** — the app supplies numbers and screenshots, not the written submission.
- **SHAP/LIME explainability** — tree visualiser and feature ranking only.
- **Authentication or multi-user persistence** — single local session.
- **Team roster / member photos in the app** — handled in the slides, with only the watermark here.
- **Algorithm comparison (Random Forest, Naive Bayes, IBk)** — J48 only in V1.
- **Grouped-by-customer CV and fold-wise preprocessing** — outside the lecture syllabus; documented as limitations.
- **Serialized model export (joblib/PMML/ONNX)** — the app, code and tree image are the submission evidence.

## Resolved Decisions

- **Model:** J48 only. No Random Forest, Naive Bayes or IBk comparison in V1.
- **Primary metric:** accuracy, with error rate, confusion matrix and per-class precision/recall/F-measure as supporting evidence.
- **Evaluation scope:** stratified 10-fold and 20-fold CV, plus random 70:30 and 80:20 holdouts. No grouped CV and no fold-wise preprocessing.
- **Model export:** no joblib/PMML/ONNX file; the model card, code and tree image are the evidence.
- **Normalisation:** reviewed but not applied; J48 is invariant to monotone scaling.
- **Related work:** Yan, C., Zhang, X., & Shen, J. (2025), used as related work only, with the explicit caveat that its 12-indicator dataset description does not match the 28-column Kaggle file. All dataset facts come from the CSV profile.
- **Watermark:** `GROUP_4`, configurable in one config constant.
- **Screenshot framing:** clean mode with no sidebar is the confirmed default for slides.
- **Ordinal direction:** `Credit_Mix` Bad=0 / Standard=1 / Good=2; `Payment_of_Min_Amount` No=0 / Yes=1; `NM` is treated as missing before encoding.
- **ML parity:** scikit-learn is the ML library; all reported results are **J48-equivalent**, never WEKA output. The caveat and viva notes are in `docs/ml-caveats.md`.

## Open Questions

None. The spec is ready for approval.
