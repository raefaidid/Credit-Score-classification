# Study Guide: ITS665 / ISP565 Data Mining & Credit Score Explorer

Welcome to your team's study guide. This folder bridges the **ITS665 / ISP565 lecture notes** (`Topic 1` to `Topic 5`) and the **6 pages of our Streamlit application** so every group member can understand Data Mining from scratch, interpret every number on the screen, and answer the lecturer's Q&A confidently.

---

## How to Study Using This Folder

Read the files in order while you have the Streamlit app open (`uv run streamlit run app.py`):

1. **[`01-business-understanding-and-kdd.md`](01-business-understanding-and-kdd.md)**
   - **Lecture link:** Topic 1 (Part 1 & Part 2) — *Introduction to Data Mining, KDD Process, Supervised Classification*.
   - **App page:** Page 1 (`Business Understanding`).
   - **What you'll learn:** What Data Mining actually is, how KDD maps to CRISP-DM, why predicting `Credit_Score` is a **Classification** task (not clustering or regression), and how to explain the related paper (Yan et al., 2025).

2. **[`02-data-understanding-and-exploration.md`](02-data-understanding-and-exploration.md)**
   - **Lecture link:** Topic 2 (`DataMining_2.pptx`) & Topic 3 — *Data Objects, Attribute Types (Nominal, Ordinal, Numeric), Mean/Std, Boxplots & IQR Outliers*.
   - **App page:** Page 2 (`Data Understanding`).
   - **What you'll learn:** How to read the WEKA-style `Current relation`, `Attribute profile`, `Numeric profile (A2.1)`, `Nominal profile (A2.2)`, why `Age = -500` or `8698` is noise, and how to read the Histogram and Boxplot.

3. **[`03-data-preparation-a2-a3-a4.md`](03-data-preparation-a2-a3-a4.md)**
   - **Lecture link:** Topic 3 (`ITS665dm_Topic3-DataPreprocessing 2020.pptx`) — *Data Cleaning, Data Transformation, Normalization, Discretization, Attribute Subset Selection*.
   - **App page:** Page 3 (`Data Preparation` — Tabs A2, A3, and A4).
   - **What you'll learn:** Every filter we applied and **why**: dropping IDs, replacing missing values (`ReplaceMissingValues`), winsorising outliers, constructing 3 financial ratios (`AddExpression`), ordinal encoding, equal-frequency binning (`Discretize`), why we **reviewed but skipped normalization** for trees, and how Information Gain selected the top 12 attributes (`file_reduced.arff`).

4. **[`04-modeling-decision-trees-and-j48.md`](04-modeling-decision-trees-and-j48.md)**
   - **Lecture link:** Topic 4 (`ITS665dm_Topic4-DecisionTree 2020.pptx`) — *Decision Tree Induction, Hunt's Algorithm, Entropy, Information Gain, Gain Ratio (C4.5 / J48), Rule Extraction, Overfitting & Pruning*.
   - **App page:** Page 4 (`Modeling`).
   - **What you'll learn:** How a Decision Tree splits data step by step, what **Entropy** and **Information Gain** mean in plain English, how to read the visual tree (`IF ... THEN ...`), what `cv10`, `cv20`, `split70`, and `split80` do, and the **J48-equivalent caveat**.

5. **[`05-evaluation-and-deployment.md`](05-evaluation-and-deployment.md)**
   - **Lecture link:** Topic 5 (`ITS665dm_Topic5-Class_measures 2020.pptx`) — *Confusion Matrix, TP/TN/FP/FN, Accuracy, Error Rate, Precision, Recall/Sensitivity, Specificity, F-Measure, Holdout vs Cross-Validation*.
   - **App pages:** Page 5 (`Evaluation`) & Page 6 (`Deployment`).
   - **What you'll learn:** How to calculate Accuracy, Precision, Recall, and Specificity by hand from our actual 3×3 confusion matrix, why **Reduced (12 features) beat Processed (21 features)** by `+3.86%` accuracy (`73.74%` vs `69.88%`), and how to present the Model Card.

6. **[`06-presentation-and-viva-cheat-sheet.md`](06-presentation-and-viva-cheat-sheet.md)**
   - **Quick-reference script** for your 10–15 minute presentation and 15 most likely lecturer Q&A questions with short, syllabus-accurate answers.

---

## Quick Map: Lecture Topics ↔ PDF Tasks ↔ App Pages

| Lecture Deck | Key Syllabus Concepts | Project PDF Task | Streamlit Page |
|---|---|---|---|
| **Topic 1 (Part 1 & 2)** | KDD Process, Supervised Learning, Classification definition | **A1** (Problem, Dataset, Related Article) | `1. Business Understanding` |
| **Topic 2** | Data Objects (tuples), Nominal vs Ordinal vs Numeric, Mean, SD, IQR, Boxplot, Histogram | **A2.1, A2.2, A2.4, A2.5** (Explore numeric/nominal, noise, outliers) | `2. Data Understanding` |
| **Topic 3** | Data Cleaning (missing values, noise), Transformation (construction, discretization, normalization), Reduction (Feature Subset Selection) | **A2.3, A2.6, A3.1–A3.5, A4.1–A4.3** (`file_cleaned.arff`, `file_processed.arff`, `file_reduced.arff`) | `3. Data Preparation` |
| **Topic 4** | Decision Tree Induction, Entropy, Information Gain, Gain Ratio, C4.5 / WEKA J48, IF-THEN Rules | **B.2, B.3, B.4, B.5** (Train J48, Tree Visualizer, run on Processed & Reduced) | `4. Modeling` |
| **Topic 5** | Holdout (70:30, 80:20), Stratified k-fold CV (k=10, k=20), Confusion Matrix, Accuracy, Error Rate, Precision, Recall, Specificity, F-Measure | **B.2, B.5, B.6** (Compare protocols, Processed vs Reduced Excel graph) | `5. Evaluation` & `6. Deployment` |
