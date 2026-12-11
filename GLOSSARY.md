# Credit Score CRISP-DM Explorer

A local Streamlit walkthrough of the ISP565/ITS665 credit-score classification project.

## Language

**Record**:
One monthly row of the dataset, identified by `ID`.
_Avoid_: Sample, instance, observation

**Customer**:
A person identified by `Customer_ID`, represented by up to eight monthly records.
_Avoid_: Account, user

**Raw dataset**:
The original `data/train.csv` before any cleaning.
_Avoid_: Original data

**Cleaned dataset**:
The A2 output after identifiers are removed, sentinels are parsed, values are validated, missing values are imputed, duplicates are removed and outliers are winsorised.
_Avoid_: Preprocessed data

**Processed dataset**:
The A3 output after attribute construction, ordinal encoding and discretisation. Bands are report-only.
_Avoid_: Transformed data, final data

**Reduced dataset**:
The A4 output containing the chosen 10–15 features plus `Credit_Score`.
_Avoid_: Selected data, feature-selected data

**Feature set**:
A named group of attributes used for modelling: `all`, `domain` or `infogain`.
_Avoid_: Attribute list, subset

**Protocol**:
A named evaluation scheme: `cv10`, `cv20`, `split70` or `split80`.
_Avoid_: Test mode, validation method

**Run**:
One J48-equivalent model trained and evaluated under one dataset stage and one protocol.
_Avoid_: Experiment, attempt

**Result**:
The persisted metrics and confusion matrix produced by a run.
_Avoid_: Score, output

**Artifact**:
A generated file recorded in the manifest, such as an ARFF, PNG or XLSX.
_Avoid_: Output file, export

**J48-equivalent**:
A C4.5-style entropy decision tree implemented with scikit-learn rather than WEKA's J48.
_Avoid_: J48, WEKA model
