# ML Caveats and Viva Notes

Audience: group members revising machine learning before the presentation. This is a study note, not a specification. It explains what the app does, what it must not claim, and the questions a marker is likely to ask. It follows the ITS665/ISP565 lecture notes.

## 1. The one-line caveat

**The app implements a J48-equivalent decision tree in scikit-learn. It is not WEKA's J48, and its numbers are not WEKA output.**

This must appear in the model card, the relevant slides and any verbal explanation. The app is the evidence source; it is not a WEKA clone.

## 2. What J48 is

J48 is WEKA's implementation of a C4.5-style decision tree. It builds a tree by repeatedly choosing the attribute that best separates the classes:

- **Internal node** — a test on one attribute.
- **Branch** — an outcome of that test.
- **Leaf** — a predicted class (`Good`, `Standard` or `Poor`).
- **Entropy** — a measure of class impurity in a group. A pure group has entropy 0.
- **Information gain** — the reduction in entropy after a split. J48 prefers splits with high gain (C4.5 also considers gain ratio).

A decision tree is the right choice for this assignment because it is interpretable and produces the tree visualiser the PDF requires. Topic 4 of the lecture notes names J48 as WEKA's C4.5 implementation.

## 3. What scikit-learn does differently

Our model is:

```python
DecisionTreeClassifier(criterion="entropy", min_samples_leaf=2, random_state=42)
```

The important difference is how nominal attributes are handled:

| | WEKA J48 | scikit-learn |
|---|---|---|
| Nominal attribute | Can split natively into multiple branches (e.g. `Credit_Mix = Bad / Standard / Good`) | Requires numeric input; categories must be ordinal-encoded |
| Candidate splits | Multiway nominal splits | Binary numeric thresholds over encoded columns |
| Tree shape | Can differ | Can differ |
| Exact metrics | Can differ | Can differ |

So the algorithm family and the evaluation protocol are the same, but the learned tree is **not bit-identical**. That is why every label says **J48-equivalent**, never "J48" or "WEKA result".

## 4. Why we accept the difference

- The PDF requires a classification method and a tree visualiser, not a specific software's exact output.
- Python gives us reproducibility, automated tests, screenshot-ready panels, ARFF exports and a headless CLI.
- The app is honest about parity limits, which is stronger than pretending Python output is WEKA output.
- J48 is the only model, so the project stays within the lecture syllabus rather than turning into an algorithm comparison.

## 5. Safe wording for slides and Q&A

**Use:**
- "We implemented a J48-equivalent C4.5-style decision tree using scikit-learn."
- "WEKA's J48 handles nominal attributes natively; scikit-learn requires encoding, so the tree structure can differ."
- "All reported metrics are Python/scikit-learn results, produced by the pipeline in this repository."
- "We evaluate the tree with 10-fold CV, 20-fold CV, 70:30 holdout and 80:20 holdout."

**Avoid:**
- "This is WEKA's J48 output."
- "Our results are identical to WEKA."
- "The tree proves the model is correct."
- "The model is 90% accurate, therefore it is fair."

## 6. Evaluation metrics used in V1

Topic 5 of the lecture notes covers accuracy, error rate, sensitivity, specificity, precision, recall, F-measure and the confusion matrix. V1 uses only those:

- **Accuracy** — percentage of test records correctly classified. This is the headline metric and the one used to choose the best result.
- **Error rate** — `1 − accuracy`.
- **Confusion matrix** — counts of actual versus predicted classes.
- **Precision** — of the records predicted as class C, how many were actually C.
- **Recall / sensitivity** — of the records actually in class C, how many were found.
- **Specificity** — of the records not in class C, how many were correctly rejected.
- **F-measure** — harmonic mean of precision and recall.

Because the classes are imbalanced (Standard 53%, Poor 29%, Good 18%), always show the confusion matrix and per-class recall alongside accuracy. Do not claim accuracy alone proves the model is good.

**Not used in V1:** Kappa, MAE, RMSE, RAE, RRSE, MCC, ROC area and PRC area. They are useful in other contexts but are outside the lecture scope.

## 7. Other caveats to revise

### Random folds share customers
There are 12,500 customers and 8 monthly rows per customer. A random split can put rows from the same customer in both training and test folds. Grouped CV would fix this, but it is outside the lecture syllabus and is **not implemented in V1**. State it as a limitation if asked.

### Preprocessing happens once
Missing-value imputation, duplicate removal and outlier winsorising are fitted on the full training set before cross-validation, matching the usual WEKA workflow. Strict fold-wise preprocessing is outside V1 and is a limitation, not a hidden feature.

### Class imbalance
Accuracy can look good while the minority `Good` class is poorly predicted. Use the confusion matrix and per-class recall to explain what the model misses.

### Information-gain selection
The `infogain` feature set is ranked once on the full labelled data, matching the WEKA Ranker workflow. Strict fold-wise ranking is outside V1.

### Ordinal encoding
`Credit_Mix` is encoded Bad=0 / Standard=1 / Good=2, and `Payment_of_Min_Amount` is No=0 / Yes=1. This imposes an order for modelling; it does not mean the gaps between categories are equal. The app displays the mapping and states this.

### Data quality
The dataset contains sentinel strings, impossible ages and extreme account/interest values. Cleaning choices (domain rules, imputation, winsorising) affect the results. The decision log records each choice and its WEKA-equivalent label.

### Normalisation
Min–max normalisation is reviewed in A3 but **not applied**, because J48 is invariant to monotone scaling. The A3 page records the decision and rationale. Do not claim normalisation improved the tree.

### No model file
The app does not export a joblib/PMML/ONNX model. The model card, code and tree image are the submission evidence. If the lecturer explicitly requires a model file, add it as a separate task.

## 8. Glossary

| Term | Meaning |
|---|---|
| **Nominal** | A category with no inherent order (e.g. occupation). |
| **Ordinal** | A category with a meaningful order (e.g. Bad < Standard < Good). |
| **Entropy** | Impurity of a set of class labels. |
| **Information gain** | Reduction in entropy after a split. |
| **Cross-validation** | Rotating train/test folds to estimate generalisation. |
| **Stratified CV** | CV that preserves the class proportions in each fold. |
| **Holdout** | A single random train/test split. |
| **Accuracy** | Correct predictions divided by total predictions. |
| **Error rate** | 1 − accuracy. |
| **Precision** | Correct positive predictions divided by all positive predictions. |
| **Recall / sensitivity** | Correct positive predictions divided by all actual positives. |
| **Specificity** | Correct negative predictions divided by all actual negatives. |
| **F-measure** | Harmonic mean of precision and recall. |
| **Confusion matrix** | Table of actual versus predicted class counts. |
| **Overfitting** | A model that learns the training data too closely and generalises poorly. |
| **Underfitting** | A model too simple to learn the training pattern. |

## 9. Likely viva questions

1. **Why J48?** It is interpretable, handles mixed data, and produces the tree visualiser the assignment requires.
2. **Why not WEKA?** The app reproduces WEKA's information output in Python for reproducibility and screenshots; WEKA is not a runtime dependency. The results are labelled J48-equivalent.
3. **Why are your numbers different from a WEKA run?** Different nominal encoding produces different candidate splits and therefore a different tree. The algorithm family and protocols are the same; the output is not claimed to be identical.
4. **Why accuracy?** It is the simplest metric in Topic 5 and WEKA's headline number; the confusion matrix and per-class recall explain the errors.
5. **Why 10 and 20 folds?** The PDF requires both; more folds means more training data per fold but higher compute cost.
6. **Why no grouped CV?** It is outside the lecture syllabus. Random folds may share customers across folds; we state that as a limitation.
7. **Why no normalisation?** J48 is invariant to monotone scaling, so it is unnecessary for this model. A3 records the decision.
8. **Why ordinal-encode `Credit_Mix`?** It has a natural order and keeps the feature count compact; the mapping is documented and the app states the interval-scale limitation.
9. **Why compare feature sets?** The PDF A4.2 asks for several sets. We compare `all`, `domain` and `infogain` with J48 at 10-fold and export the best.
10. **What is the biggest limitation?** Customer leakage in random splits, class overlap between Standard and Good, and the J48 parity difference.
11. **Did you tune the model?** No. Fixed documented defaults; hyper-parameter search is out of scope.
12. **Why no model file?** The app, code and tree image reproduce the experiment; a serialized model was outside the chosen scope.

## 10. Where this is enforced

- `SPEC.md` — Known ML Caveats and Page 4/Deployment requirements.
- `app_pages/modeling.py` — labels the model "J48-equivalent" and shows the parity note.
- `app_pages/deployment.py` — model card repeats the caveat and links this document.
- `docs/screenshots.md` — presentation checklist includes the caveat slide.
