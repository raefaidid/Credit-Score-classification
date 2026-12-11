# Part 2: Data Understanding & Exploration

**Syllabus References:** `DataMining_2.pptx` (Topic 2), `ITS665dm_Topic3-DataPreprocessing 2020.pptx` (Topic 3)  
**Streamlit Page:** `Data Understanding`  
**PDF Tasks:** `A1`, `A2.1`, `A2.2`, `A2.4`, `A2.5`

---

## 1. Core Syllabus Concepts You Need to Know

### Data Objects and Attributes (Topic 2, Slides 12–22)
- **Data Object (Record / Tuple / Instance):** One row in the dataset. In our dataset, each row represents **one monthly financial snapshot** of a customer (`100,000` rows total = `12,500` customers × `8` months each).
- **Attribute (Feature / Variable / Dimension):** One column describing a property of the record (`28` columns total).

Topic 2 classifies attributes into types:
1. **Nominal:** Categories or names with **no meaningful order** (only `=` or `≠` makes sense).
   - *Examples in our data:* `Occupation` (Scientist, Lawyer, Architect...), `Month`, `Type_of_Loan`, `Payment_Behaviour`.
   - *What statistics apply?* **Mode** (most frequent value) and **value counts**. You cannot calculate a mean of `Occupation`.
2. **Ordinal:** Categories with a **meaningful rank/order** (`<` or `>`), but the distance between ranks is not exact.
   - *Examples in our data:* `Credit_Mix` (`Bad < Standard < Good`) and the class label `Credit_Score` (`Poor < Standard < Good`).
3. **Numeric (Interval / Ratio):** Measurable quantities represented as integers or real numbers where **mean**, **minimum**, **maximum**, and **standard deviation** make sense.
   - *Examples in our data:* `Age`, `Annual_Income`, `Outstanding_Debt`, `Interest_Rate`, `Credit_Utilization_Ratio`.

### Central Tendency & Dispersion (Topic 2, Slides 25–30)
- **Mean ($\mu$):** The arithmetic average of a numeric attribute. Sensitive to extreme outliers!
- **Standard Deviation ($s$ or $\sigma$):** Measures how spread out the numbers are around the mean. A huge standard deviation is your first warning sign that a column contains **noise or extreme outliers**.
- **Quartiles & IQR (Interquartile Range):**
  - Cut sorted data into 4 equal parts: $Q_1$ (25th percentile), Median $M$ (50th percentile), $Q_3$ (75th percentile).
  - $\text{IQR} = Q_3 - Q_1$ (the middle 50% of the data).
  - **Outlier Rule (Topic 2, Slide 27 & 30):** Any point below $Q_1 - 1.5 \times \text{IQR}$ or above $Q_3 + 1.5 \times \text{IQR}$ is flagged as an outlier on a boxplot.

### Why Real-World Data is "Dirty" (Topic 3, Slide 15)
Topic 3 defines three major data quality problems, all three of which appear in our Kaggle dataset:
1. **Incomplete (Missing) data:** Lacking attribute values. In our raw CSV, missing values are hidden in two ways:
   - True empty cells (`NaN`), e.g., `Monthly_Inhand_Salary` has 15,002 empty cells.
   - **Sentinel placeholder strings** like `"NA"`, `"_"`, `"_______"`, and `"NM"`. For example, `Credit_Mix` has 20,195 rows containing `"_"`, and `Occupation` has 7,062 rows containing `"_______"`.
2. **Noisy data:** Random errors or impossible values in a measured variable.
   - *Examples in our data:* `Age` has minimum `-500` and maximum `8698`! A human cannot be `-500` or `8,698` years old. `Num_Bank_Accounts` reaches `1,798` and `Interest_Rate` reaches `5,797%`.
3. **Inconsistent / text-formatted data:**
   - `Credit_History_Age` is stored as text like `"22 Years and 1 Months"`, which must be converted into a number (`265` months) before a model can use it.

---

## 2. How to Interpret Page 2 (`Data Understanding`)

### Panel 1: `Current relation`
Mirrors the top-left box of the WEKA Explorer Preprocess tab:
- **Instances:** `100,000` (or `20,000` if the Quick Preview sidebar toggle is on).
- **Attributes:** `28` source columns.
- **Class:** `Credit_Score`.
- **Missing cells:** Total count of missing values across all cells after converting placeholders (`_`, `NA`, `_______`, `NM`) into real nulls.

### Panel 2: `Attribute profile`
Lists all 28 attributes with:
- **Type:** `numeric` vs `nominal`.
- **Missing / MissingPct:** Shows which columns are incomplete. Notice `Credit_Mix` (`20.2%`), `Monthly_Inhand_Salary` (`15.0%`), `Payment_of_Min_Amount` (`12.01%` due to `"NM"`), `Type_of_Loan` (`11.41%`), and `Credit_History_Age` (`9.03%`).
- **Distinct & Unique:** High distinct counts on `ID` (`100,000`), `Customer_ID` (`12,500`), `Name`, and `SSN` prove they are **identifiers**, not generalizable patterns.

### Panel 3: `Numeric profile (A2.1)`
Directly answers **PDF Task A2.1** (*"Study numeric attributes. Give the mean, min & max and its standard deviation"*).
- **What to point out during presentation:**
  - Look at the **Min**, **Max**, and **Mean** before cleaning!
  - `Age`: Min = `-500.00`, Max = `8698.00`, Mean = `110.93`. Because of noisy values like `8698`, the mean age is pulled up to `110.93` years!
  - `Interest_Rate`: Min = `1.00`, Max = `5797.00`, Mean = `72.47`.
  - `Num_Bank_Accounts`: Min = `-1.00`, Max = `1798.00`.
  - `Credit_Utilization_Ratio`: Min = `20.00`, Max = `50.00`, Mean = `32.29` (this is one of the few clean numeric columns with no impossible values).

### Panel 4: `Nominal profile (A2.2)`
Directly answers **PDF Task A2.2** (*"Study the nominal attributes and report the values of each attribute and the count of each"*).
- Lists every category and its exact count for `Month`, `Occupation`, `Type_of_Loan`, `Credit_Mix`, `Payment_of_Min_Amount`, `Payment_Behaviour`, and `Credit_Score`.
- Point out how `(missing)` captures the sentinel strings (e.g., `20,195` missing in `Credit_Mix` and `12,007` `"NM"` in `Payment_of_Min_Amount`).

### Panel 5: `Missing values: true nulls vs sentinels`
- Explains **why a naive import fails**: if you load the CSV into a tool without parsing sentinels, `"_"` and `"_______"` are treated as real categories instead of missing data! Our pipeline detects both `TrueMissing` (blank CSV cells) and `Sentinel` strings.

### Panel 6: `Noise and outliers (A2.4, A2.5)`
- **Noise table:** Counts exact domain-rule violations (e.g., how many rows have `Age` outside `18–100`, or `Interest_Rate` outside `0–50`).
- **Histogram of `Age` & Boxplot of `Interest_Rate` (Topic 2, Slides 29 & 37):**
  - The histogram shows most values bunched near zero while extreme noise stretches the axis to `8,000+`.
  - The boxplot shows the narrow IQR box at the bottom and individual dots extending up to `5,797`, visually proving the presence of extreme outliers.

### Panel 7 & 8: `Class distribution` & `Customers and monthly records`
- Shows the **class imbalance**: `Standard` is more than half the dataset (`53.17%`), `Poor` is `29.00%`, and `Good` is `17.83%`.
- Shows that each of the `12,500` customers appears **8 times** (once per month from January to August).
