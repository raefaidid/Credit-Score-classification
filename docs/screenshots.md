# Screenshot Checklist

Open each page with `?screenshot=1` at 1920×1080. The sidebar, toolbar and footer
are hidden, and the `GROUP_4` watermark remains visible. Every required result
is in a headed, bordered panel.

| PDF task | Page / panel | Capture |
|---|---|---|
| A1.1 dataset selection | Business Understanding → Dataset | Source, creator, license and size |
| A1.2 problem, data, article | Business Understanding → Related work | Yan et al. citation and mismatch caveat |
| A2.1 numeric statistics | Data Understanding → Numeric profile | Mean, min, max, std, missing |
| A2.2 nominal values | Data Understanding → Nominal profile | Value counts |
| A2.3 missing values | Data Understanding → Missing values | True nulls vs sentinels |
| A2.4 noise | Data Understanding → Noise and outliers | Impossible ranges and duplicates |
| A2.5 outliers | Data Understanding → Noise and outliers | Histogram and boxplot |
| A2.6 cleaned dataset | Data Preparation → A2 Cleaning | `file_cleaned.arff`, decision log, first 20 rows |
| A3.1 normalisation | Data Preparation → A3 Transformation | Reviewed-not-applied rationale |
| A3.2 discretisation | Data Preparation → A3 Transformation | Age and credit-history bands |
| A3.3 attribute construction | Data Preparation → A3 Transformation | Three constructed attributes |
| A3.4 other transformations | Data Preparation → A3 Transformation | Ordinal mapping and log |
| A3.5 processed dataset | Data Preparation → A3 Transformation | `file_processed.arff`, first 20 rows |
| A4.1 reduction | Data Preparation → A4 Reduction | Ranking and selected features |
| A4.2 feature sets | Evaluation → Processed vs reduced | `all`, `domain`, `infogain` table |
| A4.3 reduced dataset | Data Preparation → A4 Reduction | `file_reduced.arff`, first 20 rows |
| B.2 protocols | Modeling → Run information | 10-fold, 20-fold, 70:30, 80:20 |
| B.3 tree visualiser | Modeling → Tree visualiser | Download tree PNG |
| B.4 reduction method | Data Preparation → A4 Reduction | Info-gain ranking |
| B.5 reduced results | Modeling → Reduced dataset | J48 results on reduced data |
| B.6 Excel graph | Evaluation → Download comparison.xlsx | Workbook with embedded chart |
| Submission | Deployment → Artifact index | All generated files |

## Before presenting
- [ ] Run A2, A3 and A4 once so all three ARFFs exist.
- [ ] Run J48 for cv10, cv20, split70 and split80.
- [ ] Run the feature-set comparison.
- [ ] Open Evaluation and download `comparison.xlsx`.
- [ ] Open every page with `?screenshot=1` and confirm the watermark.
- [ ] Check that the 20-row PNG previews show all columns.
- [ ] Keep the J48-equivalent caveat on the modeling slide.
