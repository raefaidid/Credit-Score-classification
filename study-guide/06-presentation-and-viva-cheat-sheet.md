# Part 6: Team Presentation Guide & Viva Q&A Cheat Sheet

**Goal:** Enable a 4–5 member group to present the entire Streamlit app + slides in **10–15 minutes** and answer any lecturer Q&A question with confidence.

---

## 1. Suggested Speaking Roles for a 4–5 Member Team (10–12 Minutes Total)

The PDF brief states: *"Each member has to elaborate his/her role/contribution for groupwork... Presentation/voice over should be within maximum 15 minutes time, best is in 10 minutes."*

| Member | Pages / Tasks Owned | What to Show & Say (2–2.5 mins each) |
|---|---|---|
| **Member 1: Business & Data Understanding (A1, A2.1, A2.2)** | **Page 1 (`Business Understanding`) & Page 2 (`Data Understanding`)** | 1. Introduce the problem: classifying bank customers into `Good`, `Standard`, or `Poor` credit scores.<br>2. Show `Current relation` (`100,000` instances, `28` attributes — meets A1 criteria).<br>3. Show `Numeric profile (A2.1)` & `Nominal profile (A2.2)`: point out why raw `Age` has mean `110.93` (noise like `-500` and `8698`) and how missing values hide as `"_"` and `"NM"`.<br>4. Cite Yan et al. (2025) as related work. |
| **Member 2: Data Cleaning (A2.3–A2.6)** | **Page 3 → Tab `A2 Cleaning`** | 1. Explain the 5 cleaning steps in the `Decision log`:<br>• Drop IDs (`ID`, `Customer_ID`, `Name`, `SSN`) using `Remove`.<br>• Convert `"22 Years and 1 Months"` into `Credit_History_Months`.<br>• Filter impossible domain noise (`Age` 18–100, `Interest_Rate` 0–50).<br>• Impute missing values using `ReplaceMissingValues` (mean for numeric, mode for nominal).<br>• Winsorise 1st/99th percentile outliers.<br>2. Show the first 20 rows of `file_cleaned.arff`. |
| **Member 3: Data Transformation & Reduction (A3 & A4)** | **Page 3 → Tab `A3 Transformation` & Tab `A4 Reduction`** | 1. Show `A3 Transformation`:<br>• **Attribute Construction (`AddExpression`):** `Debt_to_Income`, `EMI_to_Income`, `Total_Accounts`.<br>• **Ordinal Encoding:** `Credit_Mix_Ord` (0,1,2) and `Payment_of_Min_Amount_Ord` (0,1).<br>• **Discretization (`Discretize`):** Equal-frequency bands (`Age_Band`, `Credit_History_Band`).<br>• **Normalization (`Normalize`):** Explain why we reviewed it but didn't apply it (Decision Trees are invariant to monotone scaling).<br>2. Show `A4 Reduction`: explain Information Gain (`InfoGainAttributeEval` + `Ranker`) selecting the Top 12 features for `file_reduced.arff`, and point out that 4 of the Top 12 were our constructed/encoded A3 features! |
| **Member 4: Model Development & Tree Visualizer (B.1–B.5)** | **Page 4 (`Modeling`)** | 1. Explain how `J48` (C4.5 Decision Tree) splits nodes using **Entropy** and **Information Gain**.<br>2. Walk through the 4 test modes required by B.2: `cv10`, `cv20`, `split70` (70:30), and `split80` (80:20).<br>3. Show the `Detailed accuracy by class` table and `Confusion matrix`.<br>4. Walk through one IF-THEN branch on the **Tree Visualiser** (`Outstanding_Debt` at the root, followed by `Credit_Mix_Ord` and `Interest_Rate`). |
| **Member 5 (or shared): Evaluation, Excel Graph & Deployment (B.6)** | **Page 5 (`Evaluation`) & Page 6 (`Deployment`)** | 1. Show the `Processed vs reduced` bar chart and `Delta table` (and open `comparison.xlsx`).<br>2. Explain the headline finding: **Reduced (12 features) beat Processed (21 features) by +3.86% accuracy** (`73.74%` vs `69.88%` on 10-fold CV; reaching `73.90%` on 20-fold CV) because removing 9 weak features reduced tree overfitting.<br>3. Show `Deployment`: Model Card, artifact index, and key limitations. |

---

## 2. Top 12 Lecturer Q&A Questions & Word-for-Word Answers

### Q1: "Why did you choose Classification instead of Clustering?"
> **Answer:** "Because our dataset has a known, predefined categorical target attribute called `Credit_Score` with three labels (`Good`, `Standard`, `Poor`). In Topic 4, predicting a categorical class label from labeled training tuples is Supervised Classification. Clustering is unsupervised and only used when class labels are unknown."

### Q2: "How did you handle missing values in A2, and why that method?"
> **Answer:** "First, we converted placeholder strings like `'_'`, `'_______'`, `'NA'`, and `'NM'` into true missing values, and cleaned impossible noise like `Age = 8698` so the averages wouldn't be corrupted. Then we applied the `ReplaceMissingValues` method — replacing missing numeric values with the attribute **mean** and missing nominal values with the attribute **mode**. We chose this over deleting rows because deleting tuples with missing values would have thrown away over 40% of our 100,000 records."

### Q3: "How did you detect and treat noise and outliers in A2?"
> **Answer:** "We separated **impossible noise** from **extreme outliers**. For noise — such as negative ages (`-500`) or interest rates of `5,797%` — we applied domain range rules (e.g., Age 18–100, Interest Rate 0–50) and treated out-of-range values as missing so they could be cleanly imputed. For extreme statistical outliers shown in our IQR boxplots, we winsorised (capped) continuous numeric columns at the 1st and 99th percentiles so extreme tails wouldn't distort summary statistics while keeping all 100,000 records."

### Q4: "Why didn't you normalize the numeric attributes in A3?"
> **Answer:** "In A3.1, the instruction notes that we may not require normalizing all attributes and asks us to explain why. We reviewed Min-Max Normalization (`[0, 1]`), but because our classifier is a **J48 Decision Tree**, tree splits test threshold inequalities like `Outstanding_Debt <= 1499.5`. Monotone scaling changes the numbers on the axis without changing the order of records or the Information Gain of any split. Leaving the attributes in their natural units keeps the tree visualiser readable in real dollars and months."

### Q5: "What attributes did you construct in A3, and did they actually help?"
> **Answer:** "We constructed three domain features equivalent to WEKA's `AddExpression`: `Debt_to_Income` (`Outstanding_Debt / Annual_Income`), `EMI_to_Income` (`Total_EMI_per_month / Monthly_Inhand_Salary`), and `Total_Accounts` (`Num_Bank_Accounts + Num_Credit_Card`). We can prove they helped because when we ran Information Gain ranking in A4, **all three constructed features ranked inside the Top 12 most informative attributes**!"

### Q6: "Why did you encode `Credit_Mix` as 0, 1, 2 instead of leaving it nominal?"
> **Answer:** "In Topic 2 Slide 16, `Credit_Mix` (`Bad`, `Standard`, `Good`) is an **ordinal attribute** because the categories have a meaningful rank order from worst to best. Encoding `Bad=0`, `Standard=1`, and `Good=2` preserves that natural order for scikit-learn's decision tree."

### Q7: "How did you reduce the attributes in A4, and how did you compare feature sets?"
> **Answer:** "We used Information Gain ranking (`InfoGainAttributeEval` with `Ranker`) to score every feature by how much it reduces class entropy, and selected the Top 12 attributes (within the 10–15 attribute requirement). For A4.2, we compared three feature sets using J48 10-fold cross-validation: `all` (21 features, `69.88%` accuracy), `domain` (13 hand-picked features, `69.96%` accuracy), and `infogain` (12 top-ranked features, `73.74%` accuracy). Because `infogain` achieved the highest accuracy with the fewest features, we saved it as `file_reduced.arff`."

### Q8: "Why did the Reduced dataset (`73.74%`) get higher accuracy than the Processed dataset (`69.88%`)?"
> **Answer:** "That is our favorite finding in Part B. When the decision tree had all 21 features in `file_processed.arff`, the extra 9 low-information features caused the lower branches of the tree to **overfit** the training data. When we removed those 9 weak features in `file_reduced.arff`, the tree focused purely on the 12 strongest credit signals, which reduced overfitting and increased test accuracy by `+3.86%`."

### Q9: "Compare your 10-fold CV, 20-fold CV, 70:30, and 80:20 results. Why is 20-fold CV the highest?"
> **Answer:** "On the reduced dataset, `split70` (70:30) got `72.25%`, `split80` (80:20) got `73.00%`, `cv10` got `73.74%`, and `cv20` got the best accuracy at `73.90%`. Accuracy increases consistently as the training share grows from 70% (`70k` rows) to 80% (`80k` rows), 90% (`90k` rows in 10-fold), and 95% (`95k` rows per fold in 20-fold). Cross-validation is also more reliable than a single holdout split because every one of the 100,000 records is tested once."

### Q10: "How do you read the Tree Visualiser? Give one rule from your tree."
> **Answer:** "We start at the root node at the top, which splits on the highest-gain attribute (`Outstanding_Debt`), and follow the True (left) or False (right) branches down to a leaf node. Each path forms an IF-THEN rule — for example, when `Outstanding_Debt` is low and `Credit_Mix_Ord` is high, the leaf predicts `Good`, whereas high `Outstanding_Debt` combined with high `Interest_Rate` leads to `Poor`."

### Q11: "In your Confusion Matrix, which class is hardest to classify and why?"
> **Answer:** "The tree separates `Good` from `Poor` very cleanly, with relatively few direct mix-ups between the two extremes. Most misclassifications happen between `Standard` and `Good` or `Standard` and `Poor`. That happens because `Standard` is the middle credit tier, so customers near the border of `Standard` share very similar debt and repayment ratios with `Good` or `Poor`."

### Q12: "Is your app running WEKA underneath, or Python?"
> **Answer:** "Our app runs a reproducible Python pipeline using `scikit-learn`'s entropy-based Decision Tree, which we label **J48-equivalent**, and exports real WEKA `.arff` files (`file_cleaned.arff`, `file_processed.arff`, `file_reduced.arff`) and the Excel comparison chart (`comparison.xlsx`). It mirrors WEKA's Preprocess and Classify outputs in a clean Streamlit interface while keeping every step automated and testable."
