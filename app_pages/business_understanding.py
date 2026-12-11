"""Business Understanding page."""

from __future__ import annotations

import streamlit as st

from credit_score import config


def render() -> None:
    st.title("Business Understanding")
    st.caption("CRISP-DM Phase 1 of 6")

    st.markdown(
        """
### The problem

A global finance company has collected basic bank details and credit-related
information about its customers. Management wants an intelligent system that
segregates customers into credit-score brackets so manual effort is reduced.

The task is **classification**: given a person's credit-related information,
predict whether their credit score is **Good**, **Standard** or **Poor**.
"""
    )

    st.markdown("### Dataset")
    left, right = st.columns([1.4, 1])
    with left:
        st.markdown(
            """
- **Source:** Kaggle — *Credit score classification*
- **Creator:** Rohan Paris (2022)
- **License:** CC0: Public Domain
- **Training file:** `data/train.csv` — 100,000 monthly records
- **Attributes:** 28 including the class label
- **Class label:** `Credit_Score` (Good / Standard / Poor)
- **Test file:** `data/test.csv` — 50,000 unlabelled records, not scored in V1
"""
        )
        st.markdown(
            "Dataset URL: https://www.kaggle.com/datasets/parisrohan/credit-score-classification"
        )
    with right:
        st.markdown(
            """
**Success criteria**

1. Reproduce A1–A4 and B in a screenshot-ready app.
2. Compare a processed dataset with a reduced dataset.
3. Explain every result with accuracy and a confusion matrix.
4. Keep the work inside the ITS665/ISP565 syllabus.
"""
        )

    st.markdown("### CRISP-DM flow")
    st.markdown(
        """
```
Dataset → Data Understanding (A1)
        → Data Preparation: cleaning (A2), transformation (A3), reduction (A4)
        → Modeling (B): J48, 10/20-fold CV, 70:30 and 80:20 splits
        → Evaluation (B.6): processed vs reduced
        → Deployment: model card and presentation evidence
```
"""
    )

    st.markdown("### Related work")
    st.markdown(
        """
**Yan, C., Zhang, X., & Shen, J. (2025).** *Credit Score Classification Using
Advanced Machine Learning: A Comprehensive Approach.* Journal of Software
Engineering and Applications, 18(3), 98–112.
https://doi.org/10.4236/jsea.2025.183007

The paper presents a CatBoost-based credit-score pipeline with feature
engineering, SMOTE and SHAP. It is related work only. Its Section 3.7.1 lists
12 indicators (Monthly Debt, Bankruptcies and others) that **does not match**
the 28-column Kaggle file used here, so all dataset facts in this app come from
the actual CSV profile.
"""
    )

    st.info(
        "Scope: J48 only; accuracy is the headline metric; grouped CV and "
        "fold-wise preprocessing are outside this version."
    )
    st.caption(f"Watermark: {config.TEAM_WATERMARK}")
