# Part 5: Evaluation & Deployment — Mastering the Numbers

**Syllabus References:** `ITS665dm_Topic5-Class_measures 2020.pptx` (Topic 5)  
**Streamlit Pages:** `Evaluation` (Page 5) & `Deployment` (Page 6)  
**PDF Tasks:** `B.2`, `B.5`, `B.6`, and `Submission`

---

## 1. How to Calculate Every Metric by Hand (Topic 5, Slides 11–21)

In Topic 5 (especially **Slide 19 & Slide 20 — the 3-class *Bunga-raya / Bunga-tanjung / Bunga-orkid* exam question**), your lecturer tests whether you can calculate **TP, TN, FP, FN, Accuracy, Precision, Recall/Sensitivity, Specificity, and F-Measure** from a **3×3 Confusion Matrix**.

Here is our **actual best result** from the app (**Reduced dataset, `infogain` top 12 features, 20-Fold Cross-Validation `cv20`**):

### Our Actual 3×3 Confusion Matrix (`n = 100,000`)

| Actual \ Predicted | Predicted `Good` | Predicted `Poor` | Predicted `Standard` | **Row Total (Actual Support)** |
|---|---:|---:|---:|---:|
| **Actual `Good`** | **12,680** | 619 | 4,529 | **17,828** |
| **Actual `Poor`** | 717 | **22,780** | 5,501 | **28,998** |
| **Actual `Standard`** | 6,416 | 8,320 | **38,438** | **53,174** |
| **Column Total (Predicted)** | **19,813** | **31,719** | **48,468** | **100,000** |

### Step 1: Overall Accuracy & Error Rate (Topic 5, Slide 11)
- **Correctly Classified Instances** = sum of the main diagonal (bold numbers):
  $$12,680 + 22,780 + 38,438 = 73,898$$
- **Incorrectly Classified Instances** = $100,000 - 73,898 = 26,102$
- **Accuracy (Recognition Rate):**
  $$\text{Accuracy} = \frac{\text{Correct}}{\text{Total}} = \frac{73,898}{100,000} = 0.7390 \text{ (or } \mathbf{73.90\%}\text{)}$$
- **Error Rate:**
  $$\text{Error Rate} = 1 - \text{Accuracy} = 1 - 0.7390 = 0.2610 \text{ (or } \mathbf{26.10\%}\text{)}$$

### Step 2: How to Find TP, FN, FP, TN for One Class (Topic 5, Slide 20)
Let's take **`Poor`** (high-risk borrowers) as our example class:
- **TP (True Positive):** Actual `Poor` correctly predicted as `Poor` = **`22,780`** (row 2, col 2).
- **FN (False Negative):** Actual `Poor` wrongly predicted as `Good` or `Standard` = $717 + 5,501 =$ **`6,218`** (rest of row 2).
- **FP (False Positive):** Other classes wrongly predicted as `Poor` = $619 + 8,320 =$ **`8,939`** (rest of col 2).
- **TN (True Negative):** All other cells that are neither row 2 nor col 2:
  $$100,000 - (22,780 + 6,218 + 8,939) = \mathbf{62,063}$$

### Step 3: Per-Class Formulas (Topic 5, Slides 13–21)
Using the numbers for **`Poor`** above:
1. **Precision (Exactness — "When the tree predicts Poor, how often is it right?"):**
   $$\text{Precision}_{\text{Poor}} = \frac{TP}{TP + FP} = \frac{22,780}{22,780 + 8,939} = \frac{22,780}{31,719} = \mathbf{0.7182} \text{ (71.82\%)}$$
2. **Recall / Sensitivity (Completeness — "Out of all true Poor records, how many did the tree catch?"):**
   $$\text{Recall}_{\text{Poor}} = \text{Sensitivity}_{\text{Poor}} = \frac{TP}{TP + FN} = \frac{22,780}{28,998} = \mathbf{0.7856} \text{ (78.56\%)}$$
3. **Specificity ("Out of all non-Poor records, how many were correctly NOT labeled Poor?"):**
   $$\text{Specificity}_{\text{Poor}} = \frac{TN}{TN + FP} = \frac{62,063}{62,063 + 8,939} = \frac{62,063}{71,002} = \mathbf{0.8741} \text{ (87.41\%)}$$
4. **F-Measure ($F_1$-Score — Harmonic mean of Precision and Recall):**
   $$F_1 = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}} = \frac{2 \times 0.7182 \times 0.7856}{0.7182 + 0.7856} = \mathbf{0.7504}$$

> **Team Tip:** Every single number in that worked example matches the **`Detailed accuracy by class`** table on Page 4 of your Streamlit app! If the lecturer asks *"Where did 0.7856 come from?"*, any teammate can point to row 2 of the confusion matrix and say: *"22,780 divided by 28,998 total Poor records."*

---

## 2. How to Interpret Page 5 (`Evaluation`) — The Complete Results Story

Page 5 brings together **all 10 experimental runs** to answer **PDF Tasks A4.2, B.2, B.5, and B.6**. Here is the exact summary table shown in the app:

| Dataset | Feature Set | # of Features | Protocol | Accuracy | Error Rate |
|---|---|---:|---|---:|---:|
| **Processed (`file_processed.arff`)** | `all` | 21 | `cv10` (10-fold CV) | **69.88%** | 30.12% |
| **Processed (`file_processed.arff`)** | `all` | 21 | `cv20` (20-fold CV) | **69.98%** | 30.02% |
| **Processed (`file_processed.arff`)** | `all` | 21 | `split70` (70:30 split) | **68.24%** | 31.76% |
| **Processed (`file_processed.arff`)** | `all` | 21 | `split80` (80:20 split) | **68.76%** | 31.24% |
| **Processed (A4.2 comparison)** | `domain` | 13 | `cv10` (10-fold CV) | **69.96%** | 30.04% |
| **Processed (A4.2 comparison)** | `infogain` | 12 | `cv10` (10-fold CV) | **73.74%** | 26.26% |
| **Reduced (`file_reduced.arff`)** | `infogain` | 12 | `cv10` (10-fold CV) | **73.74%** | 26.26% |
| **Reduced (`file_reduced.arff`)** | `infogain` | 12 | `cv20` (20-fold CV) | **73.90%** | 26.10% |
| **Reduced (`file_reduced.arff`)** | `infogain` | 12 | `split70` (70:30 split) | **72.25%** | 27.75% |
| **Reduced (`file_reduced.arff`)** | `infogain` | 12 | `split80` (80:20 split) | **73.00%** | 27.00% |

### Four Key Insights Your Team Should Explain on Page 5:

1. **Why did `Reduced` (12 features) beat `Processed` (21 features) across every single protocol? (PDF Task B.6)**
   - At 10-fold CV, accuracy jumped from **`69.88%` (Processed - all 21 features)** to **`73.74%` (Reduced - top 12 features)** — a gain of **`+3.86%`** (error rate dropped by `-3.86%`).
   - **Syllabus explanation (Topic 3 Slide 42 & Topic 4 Slide 51):** An unpruned decision tree is greedy. When given 21 features, noisy or less informative attributes cause the lower branches of the tree to **overfit** the training folds. Removing the 9 weakest attributes via **Information Gain Attribute Subset Selection (A4)** stopped the tree from splitting on weak features, improving generalization on unseen test folds!
2. **Why did `infogain` (73.74%) beat `domain` (69.96%) and `all` (69.88%)? (PDF Task A4.2)**
   - Our manual `domain` list missed two of the constructed ratio/EMI features (`EMI_to_Income`, `Total_EMI_per_month`) that had high Information Gain. Data-driven ranking (`InfoGainAttributeEval`) automatically kept the 12 features with the strongest entropy reduction.
3. **Why does `cv20` (`73.90%`) slightly beat `cv10` (`73.74%`), and why does `split80` (`73.00%`) beat `split70` (`72.25%`)? (PDF Task B.2)**
   - **Training set size:** In `cv20`, each tree learns from **95% of the data (95,000 rows)** per fold, compared to **90% (90,000 rows)** in `cv10`, **80% (80,000 rows)** in `split80`, and **70% (70,000 rows)** in `split70`. With more training tuples, a decision tree estimates split thresholds more accurately.
4. **Where do most errors happen in the Confusion Matrix?**
   - Look at the two confusion matrices at the bottom of Page 5: the tree rarely confuses `Good` with `Poor` (only `619` `Good` rows were predicted as `Poor`).
   - Almost all errors happen between **`Standard` and `Good`** or **`Standard` and `Poor`**, because `Standard` is the middle credit bracket whose financial characteristics overlap with both neighbors (matching the exact finding in Yan et al., 2025!).

---

## 3. How to Interpret Page 6 (`Deployment`)

Page 6 is your **project wrap-up and submission hub**:
- **Model Card:** Summarizes the intended use, algorithm (`J48-equivalent`), training dataset (`100,000` records), target (`Credit_Score`), primary metric (`Accuracy`), and privacy rule (`ID`, `Customer_ID`, `Name`, and `SSN` are completely removed).
- **Best Recorded Result:** Displays the winning configuration (`reduced / infogain / cv20` at **`73.90%`** accuracy).
- **Artifact Index:** Shows the exact file sizes of `file_cleaned.arff`, `file_processed.arff`, `file_reduced.arff`, `comparison.xlsx`, and the 10 JSON result files so the lecturer can verify every deliverable exists.
- **Screenshot Checklist & Limitations:** Reminds the team how to use `?screenshot=1` and transparently states the project boundaries (e.g., `J48-equivalent` Python implementation, repeated monthly customer records across random splits, and single-pass feature ranking).
