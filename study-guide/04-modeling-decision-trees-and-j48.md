# Part 4: Modeling — Decision Trees & J48

**Syllabus References:** `ITS665dm_Topic4-DecisionTree 2020.pptx` (Topic 4), `ITS665dm_Topic5-Class_measures 2020.pptx` (Topic 5)  
**Streamlit Page:** `Modeling`  
**PDF Tasks:** `B.1`, `B.2`, `B.3`, `B.5`

---

## 1. Core Syllabus Concepts You Need to Know

### What is a Decision Tree? (Topic 4, Slides 18–26)
A Decision Tree is a flowchart-like structure built in a **top-down recursive divide-and-conquer** manner (Hunt's Algorithm):
- **Root Node:** The very top node containing all training records before any split.
- **Internal Node:** A test condition on one attribute (e.g., `Outstanding_Debt <= 1499.5`).
- **Branch:** The outcome of the test (`True` goes left, `False` goes right).
- **Leaf Node (Terminal Node):** Holds the final predicted class label (`Good`, `Standard`, or `Poor`).

### How Does the Tree Choose the Best Split? (Topic 4, Slides 31–36, 42–47)
A greedy tree wants each split to make the child nodes as **pure (homogeneous)** as possible — meaning a node contains mostly one class.
1. **Entropy / Expected Information $\text{Info}(D)$ (Slide 34):**
   Measures the impurity (mix of classes) in dataset $D$:
   $$\text{Info}(D) = -\sum_{i=1}^{m} p_i \log_2(p_i)$$
   - If a node has 100% `Good` records, **Entropy = 0** (perfectly pure).
   - If a node is an equal mix of `Good`, `Standard`, and `Poor`, **Entropy is high** (very impure).
2. **Information Gain $\text{Gain}(A)$ (Slide 34):**
   $$\text{Gain}(A) = \text{Info}(D) - \text{Info}_A(D)$$
   - It measures **how much entropy drops** when we split on attribute $A$.
   - The attribute with the **largest reduction in impurity (highest gain)** is chosen as the splitting node.
3. **Continuous Attributes (Slides 42–43):**
   - For numeric columns like `Outstanding_Debt`, the algorithm sorts the values and tests split midpoints $(a_i + a_{i+1})/2$, picking the binary split (`A <= split_point` vs `A > split_point`) with minimum expected information requirement.
4. **C4.5 and WEKA's J48 (Slide 47):**
   - Quinlan's ID3 evolved into **C4.5** (which normalizes Information Gain by SplitInfo, called *Gain Ratio*, and handles continuous attributes and pruning).
   - In WEKA, the Java implementation of C4.5 is called **J48**.
   - In our Python app, we use `DecisionTreeClassifier(criterion="entropy", min_samples_leaf=2, random_state=42)`, which uses the same information-theoretic **entropy** splitting criterion and a minimum leaf size of 2 (`-M 2` in WEKA J48).

### Rule Extraction (Topic 4, Slide 41)
Every path from the **Root Node** down to a **Leaf Node** can be read as an **IF-THEN classification rule**:
> `IF Outstanding_Debt <= 1499.5 AND Credit_Mix_Ord > 0.5 AND Delay_from_due_date <= 15.5 THEN Credit_Score = Good`
Topic 4 Slide 41 highlights that IF-THEN rules are mutually exclusive, exhaustive, and easy for humans to understand.

### Overfitting & Why Full Trees Make Errors (Topic 4, Slide 51; Topic 5, Slides 4–9)
- **Overfitting:** When a tree grows too deep and has too many branches, it memorizes noise or specific training records instead of the general pattern.
- **Why does our tree visualization show depth 3 (`max_depth=3`) on screen?**
  - A full tree trained on 100,000 rows has thousands of nodes and would look like a solid black smudge if drawn all at once.
  - The app trains the full J48-equivalent tree for evaluation, and draws the **top 3 levels** in the Tree Visualiser so you and the lecturer can clearly read the most important root splits and IF-THEN rules!

---

## 2. Testing Options Required by PDF Task B.2

The PDF requires testing our classification model under **four specific protocols** (all taught in Topic 5, Slides 22–26):

| Protocol in App | What It Means (Topic 5 Syllabus) | Train Records | Test Records |
|---|---|---|---|
| **`cv10`** | **Stratified 10-Fold Cross-Validation:** Data is divided into 10 equal folds preserving class proportions. Trains on 9 folds (90k), tests on 1 fold (10k), repeated 10 times so every record is tested once. | 90,000 per fold | 100,000 total (10k × 10) |
| **`cv20`** | **Stratified 20-Fold Cross-Validation:** Divided into 20 folds. Trains on 19 folds (95k), tests on 1 fold (5k), repeated 20 times. Slightly higher accuracy because each fold gets 95% training data! | 95,000 per fold | 100,000 total (5k × 20) |
| **`split70`** | **Holdout Method (70:30 Percentage Split):** Randomly partitions data into 70% training set and 30% independent test set. | 70,000 | 30,000 |
| **`split80`** | **Holdout Method (80:20 Percentage Split):** Randomly partitions data into 80% training set and 20% independent test set. | 80,000 | 20,000 |

---

## 3. How to Interpret Page 4 (`Modeling`)

When you select a **Dataset** (`processed` or `reduced`) and a **Protocol** (`cv10`, `cv20`, `split70`, `split80`) and click **Run J48**:

1. **`Run information` box:**
   - Shows the exact scheme (`J48-equivalent (entropy, min_samples_leaf=2)`), dataset name, number of instances (`100,000` for CV, `30,000` for 70:30, `20,000` for 80:20), number of attributes (`22` for processed, `13` for reduced), and test mode.
2. **4 Headline Metric Cards:**
   - **Accuracy:** Percentage of test records classified into the correct `Credit_Score` bracket.
   - **Error rate:** $100\% - \text{Accuracy}$.
   - **Correct / Incorrect:** Exact count of test tuples predicted right vs wrong.
3. **`Detailed accuracy by class` table:**
   - Shows `Precision`, `Recall`, `F-Measure`, `Sensitivity`, `Specificity`, and `Support` for each of the 3 classes (`Good`, `Poor`, `Standard`). *(See Part 5 for the exact formulas!)*
4. **`Confusion matrix` heatmap:**
   - Rows = **Actual (True) class**; Columns = **Predicted class**.
   - The diagonal cells (top-left to bottom-right) are the **correct predictions**. Off-diagonal cells are **misclassifications**.
5. **`Tree visualiser` (PDF Task B.3):**
   - Each box in the tree shows:
     - Line 1: **Splitting condition** (e.g., `Outstanding_Debt <= 1499.5`).
     - Line 2: **`entropy = ...`** (how mixed the classes are at that node).
     - Line 3: **`samples = ...`** (how many training records reached that node).
     - Line 4: **`value = [count_Good, count_Poor, count_Standard]`**.
     - Line 5: **`class = ...`** (the majority class at that node).
6. **`Feature-set comparison (A4.2)` at the bottom:**
   - Compares 10-fold CV accuracy across `all` (`69.88%`), `domain` (`69.96%`), and `infogain` (`73.74%`), proving why `infogain` (top 12 features) was chosen for `file_reduced.arff`.
