# Part 1: Business Understanding, KDD & Classification

**Syllabus References:** `DataMining_1_Part1.pptx`, `DataMining_1_Part2.pptx`  
**Streamlit Page:** `Business Understanding`  
**PDF Task:** `A1. Data Acquisition and Data Understanding`

---

## 1. Core Syllabus Concepts You Need to Know

### What is Data Mining? (Topic 1, Slide 14)
In the lecture notes (Han & Kamber), Data Mining is defined as:
> *"The process of extracting **interesting, non-trivial, implicit, previously unknown, and potentially useful** patterns or knowledge from large amounts of data."*

- **Not Data Mining:** Looking up a customer's balance in a database or calculating total revenue (that is just a database query or simple statistics).
- **Data Mining:** Automatically discovering the hidden rules that separate a `Good` credit score customer from a `Poor` credit score customer across 100,000 records.

### KDD vs. CRISP-DM (Topic 1, Slides 31–36)
Your lecture slides teach the **KDD (Knowledge Discovery in Databases)** process, while our app organizes pages using **CRISP-DM** (the industry standard flow). They are the exact same journey:

| KDD Step (Lecture Notes) | CRISP-DM Page (Our App) | Project PDF Task |
|---|---|---|
| 1. Develop understanding of application domain | **Page 1: Business Understanding** | A1.1, A1.2, A1.3 |
| 2. Target data selection & exploration | **Page 2: Data Understanding** | A2.1, A2.2 |
| 3. Data Cleaning, Transformation & Reduction | **Page 3: Data Preparation** | A2.3–A2.6, A3, A4 |
| 4. Data Mining (Model Construction) | **Page 4: Modeling** | B.1, B.2, B.3, B.5 |
| 5. Pattern Evaluation | **Page 5: Evaluation** | B.6 |
| 6. Knowledge Presentation / Usage | **Page 6: Deployment** | Submission & Model Card |

### Why is this Project "Classification"? (Topic 1 Part 2, Slide 16; Topic 4, Slide 7)
In Data Mining, there are two main learning styles:
1. **Supervised Learning (Classification):** Every training record comes with a known **class label** (output). The algorithm learns from the labeled training set so it can classify unseen records.
2. **Unsupervised Learning (Clustering):** There is **no class label**. The algorithm groups similar records together on its own (e.g., k-means).

Our dataset has a known categorical target column called **`Credit_Score`** with three predefined classes:
- **`Standard`** (53,174 records — 53.17%)
- **`Poor`** (28,998 records — 29.00%)
- **`Good`** (17,828 records — 17.83%)

Because we are predicting a **discrete categorical class label** (`Good`, `Standard`, or `Poor`) from labeled examples, this is **multi-class supervised classification**. (If we were predicting a continuous dollar amount like `Annual_Income`, Topic 4 Slide 12 calls that *Numeric Prediction / Regression*).

---

## 2. How to Interpret Page 1 (`Business Understanding`)

When you open the **Business Understanding** page in the Streamlit app, here is what each section means and how to explain it:

### Panel 1: The Problem
- **Business context:** Banks receive thousands of loan and credit card applications. Reviewing financial histories manually is slow and inconsistent.
- **Data mining goal:** Build a Decision Tree classifier (`J48-equivalent`) that reads a customer's financial behavior (debt, EMI payments, delayed payments, credit mix, etc.) and automatically assigns them to `Good`, `Standard`, or `Poor`.

### Panel 2: Dataset Card (Why our dataset satisfies PDF Task A1.1)
The PDF brief requires:
- *At least 3,000 instances:* We have **100,000 instances** in `data/train.csv`.
- *Between 20 and 30 attributes including the class label:* We have **28 attributes** (27 input attributes + 1 class label `Credit_Score`).
- *Good mix of numeric and nominal attributes:* We have numeric attributes (e.g., `Age`, `Annual_Income`, `Outstanding_Debt`) and nominal attributes (e.g., `Occupation`, `Credit_Mix`, `Payment_Behaviour`).
- *Some missing values:* Yes — up to **20.2% missing** in `Credit_Mix` and **15.0% missing** in `Monthly_Inhand_Salary`.
- *More than 2 class labels:* Yes — **3 classes** (`Good`, `Standard`, `Poor`).

> **Why don't we use `data/test.csv` for evaluation?**  
> In Kaggle competitions, `test.csv` (50,000 rows) has **no `Credit_Score` column** (it is unlabelled). In Topic 5, to calculate Accuracy and a Confusion Matrix, we must compare the model's predicted class against the **true known class**. Therefore, all training and testing (10-fold CV, 20-fold CV, 70:30 split, 80:20 split) are performed on the 100,000 labelled rows in `data/train.csv`.

### Panel 3: Related Work (PDF Task A1.2)
- **Paper cited:** Yan, C., Zhang, X., & Shen, J. (2025), *"Credit Score Classification Using Advanced Machine Learning: A Comprehensive Approach"*, Journal of Software Engineering and Applications.
- **What we learned from the paper:**
  1. **Domain ratios matter:** Combining raw columns into financial ratios like **Debt-to-Income** improves credit risk separation (we use this idea in A3 Attribute Construction!).
  2. **The `Standard` class is the hardest to separate:** Because `Standard` sits in the middle between `Poor` and `Good`, its financial behaviors overlap with both extremes.
- **Important caveat on the page:** Although Yan et al. cite the same Kaggle URL, their text lists 12 features (like *Bankruptcies*) from a different credit dataset. Our app points this out honestly so we only use the paper for *conceptual background*, while taking all dataset statistics strictly from our 28-column CSV.
