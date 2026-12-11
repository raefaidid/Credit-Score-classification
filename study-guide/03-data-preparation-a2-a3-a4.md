# Part 3: Data Preparation (A2 Cleaning, A3 Transformation, A4 Reduction)

**Syllabus References:** `ITS665dm_Topic3-DataPreprocessing 2020.pptx` (Topic 3), `ITS665dm_Topic4-DecisionTree 2020.pptx` (Topic 4)  
**Streamlit Page:** `Data Preparation` (3 Tabs: `A2 Cleaning`, `A3 Transformation`, `A4 Reduction`)  
**PDF Tasks:** `A2.3–A2.6`, `A3.1–A3.5`, `A4.1–A4.3`

---

## 1. Tab 1 — A2 Cleaning (`file_cleaned.arff`)

### Syllabus Concepts (Topic 3, Slides 11, 16–24, 45)
Topic 3 states that **Data Cleaning** deals with:
1. **Removing irrelevant attributes (Slide 45):** Attributes like student ID or customer name contain no generalizable pattern for classification.
2. **Filling in missing values (Slide 18):**
   - *Ignore the tuple:* Bad when many rows have missing values (we would lose >40% of our data!).
   - *Fill automatically with attribute mean (numeric) or most probable/frequent value — mode (nominal):* This is exactly what WEKA's **`ReplaceMissingValues`** filter does.
3. **Smoothing noisy data & handling outliers (Slides 19–24):**
   - Impossible values (noise) like `Age = -500` or `Interest_Rate = 5797` must be removed or treated before calculating means.
   - Extreme outliers can be capped (winsorised) at the 1st and 99th percentiles so they don't distort the dataset while preserving all 100,000 rows.

### Step-by-Step: What Happens When You Click `Run cleaning`
1. **Remove Identifiers (WEKA equivalent: `Remove`):**
   - Drops `ID`, `Customer_ID`, `Name`, and `SSN`.
   - *Why?* Two reasons: (a) Topic 3 Slide 45 — IDs are **irrelevant attributes** that cause a decision tree to memorize individuals (overfitting) instead of learning financial rules; (b) `Name` and `SSN` are private personal identifiers (PII).
2. **Parse Text & Sentinels:**
   - Converts `"NA"`, `"_"`, `"_______"`, and `"NM"` into true missing values (`?` in ARFF).
   - Converts `Credit_History_Age` (e.g., `"22 Years and 1 Months"`) into numeric **`Credit_History_Months`** (`265.0`).
3. **Clean Impossible Noise (Domain Rules):**
   - Any value outside realistic domain bounds is set to missing (`NaN`) so it gets imputed cleanly:
     - `Age`: must be `18` to `100` (removes `-500` and `8698`).
     - `Num_Bank_Accounts`, `Num_Credit_Card`, `Num_of_Loan`: must be `0` to `20` (removes `-100` and `1798`).
     - `Interest_Rate`: must be `0` to `50` (removes `5797`).
     - `Delay_from_due_date`: `0` to `90`; `Num_of_Delayed_Payment`: `0` to `50`.
4. **Impute Missing Values (WEKA equivalent: `ReplaceMissingValues`):**
   - Every missing numeric value is replaced with the **column mean** (after noise was removed, so the mean is clean!).
   - Every missing nominal value is replaced with the **column mode** (most frequent category).
5. **Winsorise Outliers (1st / 99th percentile clipping):**
   - Caps extreme tails on continuous numeric features at the 1st and 99th percentiles instead of deleting rows.
6. **Save `file_cleaned.arff` & Render 20-Row Preview (PDF Task A2.6):**
   - Exports a valid WEKA `.arff` file (`100,000` rows × `25` columns) and displays the first 20 rows with all columns.

---

## 2. Tab 2 — A3 Transformation (`file_processed.arff`)

### Syllabus Concepts (Topic 3, Slides 33–36, 56; Topic 4, Slide 54)
Topic 3 defines **Data Transformation** as converting data into forms appropriate for mining:
- **Attribute Construction (Topic 3 Slide 34; Topic 4 Slide 54):** Creating new, high-signal attributes from existing ones (e.g., financial ratios). In WEKA, this uses the **`AddExpression`** filter.
- **Discretization / Binning (Topic 3 Slides 20–23, 56):** Dividing the range of a continuous attribute into intervals (bins).
  - *Equal-width (distance) partitioning:* Divides range $(B - A)/N$, which gets skewed by outliers.
  - *Equal-depth (frequency) partitioning:* Each bin contains approximately the **same number of samples** (quantiles) — handles skewed data well. In WEKA, this uses **`Discretize`**.
- **Normalization (Topic 3 Slides 34–36):** Scaling numeric attributes into a small range like $[0.0, 1.0]$ (Min-Max), Z-score $(\frac{v - \mu}{\sigma})$, or Decimal scaling.

### Step-by-Step: What Happens When You Click `Run transformation`
1. **Attribute Construction (PDF Task A3.3 — WEKA equivalent: `AddExpression`):**
   We construct **3 domain features** (inspired by financial risk analysis and Yan et al., 2025):
   - **`Debt_to_Income`** $`= \frac{\text{Outstanding\_Debt}}{\text{Annual\_Income}}`$ (measures debt burden relative to yearly income).
   - **`EMI_to_Income`** $`= \frac{\text{Total\_EMI\_per\_month}}{\text{Monthly\_Inhand\_Salary}}`$ (measures monthly loan repayment pressure).
   - **`Total_Accounts`** $`= \text{Num\_Bank\_Accounts} + \text{Num\_Credit\_Card}`$ (total active banking products).
2. **Ordinal Encoding (PDF Task A3.4 — Other specific processes):**
   - `Credit_Mix` has a natural rank order (Topic 2, Slide 16: Ordinal attributes). We map:
     - `Bad` $\rightarrow 0$, `Standard` $\rightarrow 1$, `Good` $\rightarrow 2$ (stored as **`Credit_Mix_Ord`**).
   - `Payment_of_Min_Amount` maps:
     - `No` $\rightarrow 0$, `Yes` $\rightarrow 1$ (stored as **`Payment_of_Min_Amount_Ord`**; `"NM"` was already treated as missing and mode-imputed).
3. **Discretization (PDF Task A3.2 — WEKA equivalent: `Discretize`):**
   - **`Age_Band`**: Equal-frequency binning (`pd.qcut`) of `Age` into **4 bins** (`Q1`, `Q2`, `Q3`, `Q4` — each holding 25% of records).
   - **`Credit_History_Band`**: Equal-frequency binning of `Credit_History_Months` into **3 bins** (`Short`, `Medium`, `Long` — each holding 33.3% of records).
   - *Note:* These bands are kept in `file_processed.arff` to demonstrate A3.2 discretization, while the raw numeric columns (`Age`, `Credit_History_Months`) are used by the tree so no split precision is lost.
4. **Normalization Reviewed, Not Applied (PDF Task A3.1):**
   - Look closely at the PDF prompt for A3.1: *"*You may not require to normalize all attributes. Explain why you do the normalization on the attributes."*
   - **Why did we review Min-Max Normalization (`Normalize`) but NOT apply it?**
     - Because our model is a **Decision Tree (`J48`)**! A Decision Tree splits a numeric attribute by testing a threshold like `Outstanding_Debt <= 1420.50` (Topic 4, Slide 42).
     - Scaling a column monotonically to $[0, 1]$ changes the numbers on the axis, but **never changes the order of the records or the Information Gain of any split**.
     - Leaving the numbers unnormalized keeps the Decision Tree rules human-readable in real dollars, years, and percentages (e.g., `Outstanding_Debt <= $1,500` instead of `Outstanding_Debt <= 0.312`).
5. **Save `file_processed.arff` & Render 20-Row Preview (PDF Task A3.5):**
   - Exports `file_processed.arff` (`100,000` rows × `30` columns) with the first 20 rows displayed.

---

## 3. Tab 3 — A4 Reduction (`file_reduced.arff`)

### Syllabus Concepts (Topic 3, Slides 38–45; Topic 4, Slide 34)
- **What is Data Reduction? (Topic 3, Slide 38):** Obtaining a reduced representation of the dataset that is **much smaller in volume** (fewer columns) but **closely maintains or even improves analytical accuracy**.
- **Attribute Subset Selection (Topic 3, Slides 42–45):** Removing **irrelevant** and **redundant** attributes so the model trains faster, is easier to interpret, and avoids overfitting.
- **How does `InfoGainAttributeEval` + `Ranker` work? (Topic 4, Slide 34):**
  - It measures how much **Information Gain** (reduction in class entropy) each attribute provides with respect to `Credit_Score`.
  - It ranks all numeric/encoded candidate attributes from highest score to lowest score, and we keep the **Top 12** (satisfying the PDF note: *"The relevant attributes should be within 10-15 attributes"*).

### Step-by-Step: What Happens When You Click `Run reduction`
1. **Ranks all 21 candidate features** by Information Gain (`mutual_info_classif`).
2. **Selects the Top 12 features (`infogain` set):**
   1. `Outstanding_Debt`
   2. `Annual_Income`
   3. `Debt_to_Income` *(constructed in A3!)*
   4. `Total_EMI_per_month`
   5. `Monthly_Inhand_Salary`
   6. `EMI_to_Income` *(constructed in A3!)*
   7. `Interest_Rate`
   8. `Credit_Mix_Ord` *(ordinal-encoded in A3!)*
   9. `Total_Accounts` *(constructed in A3!)*
   10. `Delay_from_due_date`
   11. `Num_Credit_Inquiries`
   12. `Num_Credit_Card`
   *(Notice that **4 of the Top 12 most informative features** were created during our A3 Transformation step! That proves A3 directly helped A4 and Part B.)*
3. **Compares 3 Feature Sets (PDF Task A4.2):**
   - **`all` (21 features):** Every numeric/encoded feature in `file_processed.arff`.
   - **`domain` (13 features):** Hand-picked financial indicators based on domain knowledge.
   - **`infogain` (12 features):** The top 12 ranked by Information Gain.
4. **Saves `file_reduced.arff` (`12` features + `Credit_Score` = `13` columns)** and renders the 20-row preview (PDF Task A4.3).
