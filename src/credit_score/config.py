"""Central paths, constants and documented domain rules."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data"
TRAIN_PATH = DATA_DIR / "train.csv"
TEST_PATH = DATA_DIR / "test.csv"

ARTIFACTS_DIR = ROOT / "artifacts"
CLEANED_DIR = ARTIFACTS_DIR / "cleaned"
PROCESSED_DIR = ARTIFACTS_DIR / "processed"
REDUCED_DIR = ARTIFACTS_DIR / "reduced"
RESULTS_DIR = ARTIFACTS_DIR / "results"
FIGURES_DIR = ARTIFACTS_DIR / "figures"
PREVIEWS_DIR = ARTIFACTS_DIR / "previews"
REPORTS_DIR = ARTIFACTS_DIR / "reports"

CLEANED_PATH = CLEANED_DIR / "file_cleaned.arff"
PROCESSED_PATH = PROCESSED_DIR / "file_processed.arff"
REDUCED_PATH = REDUCED_DIR / "file_reduced.arff"
MANIFEST_PATH = ARTIFACTS_DIR / "manifest.json"
COMPARISON_PATH = REPORTS_DIR / "comparison.xlsx"

SEED = 42
TARGET = "Credit_Score"
ID_COLUMNS = ("ID", "Customer_ID", "Name", "SSN")
CLASS_ORDER = ("Good", "Poor", "Standard")

SENTINELS = ("", "NA", "_", "_______", "NM")
CREDIT_HISTORY_COLUMN = "Credit_History_Age"
CREDIT_HISTORY_MONTHS = "Credit_History_Months"

NUMERIC_COLUMNS = [
    "Age",
    "Annual_Income",
    "Monthly_Inhand_Salary",
    "Num_Bank_Accounts",
    "Num_Credit_Card",
    "Interest_Rate",
    "Num_of_Loan",
    "Delay_from_due_date",
    "Num_of_Delayed_Payment",
    "Changed_Credit_Limit",
    "Num_Credit_Inquiries",
    "Outstanding_Debt",
    "Credit_Utilization_Ratio",
    "Total_EMI_per_month",
    "Amount_invested_monthly",
    "Monthly_Balance",
]

NOMINAL_COLUMNS = [
    "Month",
    "Occupation",
    "Type_of_Loan",
    "Credit_Mix",
    "Payment_of_Min_Amount",
    "Payment_Behaviour",
    TARGET,
]

DOMAIN_RULES: dict[str, tuple[float, float]] = {
    "Age": (18, 100),
    "Annual_Income": (1, 100_000_000),
    "Monthly_Inhand_Salary": (0, 10_000_000),
    "Num_Bank_Accounts": (0, 20),
    "Num_Credit_Card": (0, 20),
    "Interest_Rate": (0, 50),
    "Num_of_Loan": (0, 20),
    "Delay_from_due_date": (0, 90),
    "Num_of_Delayed_Payment": (0, 50),
    "Changed_Credit_Limit": (-10_000, 100_000),
    "Num_Credit_Inquiries": (0, 50),
    "Outstanding_Debt": (0, 100_000_000),
    "Credit_Utilization_Ratio": (0, 100),
    "Total_EMI_per_month": (0, 10_000_000),
    "Amount_invested_monthly": (0, 10_000_000),
    "Monthly_Balance": (-10_000_000, 10_000_000),
    CREDIT_HISTORY_MONTHS: (0, 1_200),
}

WINSOR_COLUMNS = [
    "Annual_Income",
    "Monthly_Inhand_Salary",
    "Num_Bank_Accounts",
    "Num_Credit_Card",
    "Interest_Rate",
    "Num_of_Loan",
    "Delay_from_due_date",
    "Num_of_Delayed_Payment",
    "Changed_Credit_Limit",
    "Num_Credit_Inquiries",
    "Outstanding_Debt",
    "Credit_Utilization_Ratio",
    "Total_EMI_per_month",
    "Amount_invested_monthly",
    "Monthly_Balance",
    CREDIT_HISTORY_MONTHS,
]

ORDINAL_MAPS: dict[str, dict[str, int]] = {
    "Credit_Mix": {"Bad": 0, "Standard": 1, "Good": 2},
    "Payment_of_Min_Amount": {"No": 0, "Yes": 1},
}
ORDINAL_SUFFIX = "_Ord"

DOMAIN_FEATURES = [
    "Annual_Income",
    "Num_Bank_Accounts",
    "Num_Credit_Card",
    "Interest_Rate",
    "Num_of_Loan",
    "Delay_from_due_date",
    "Num_of_Delayed_Payment",
    "Credit_Mix_Ord",
    "Outstanding_Debt",
    "Credit_Utilization_Ratio",
    CREDIT_HISTORY_MONTHS,
    "Payment_of_Min_Amount_Ord",
    "Monthly_Balance",
]

REPORT_ONLY_COLUMNS = ("Age_Band", "Credit_History_Band")
FEATURE_SET_NAMES = ("all", "domain", "infogain")
INFOGAIN_TOP_K = 12
PROTOCOLS = ("cv10", "cv20", "split70", "split80")
CV_FOLDS = {"cv10": 10, "cv20": 20}
SPLIT_SIZES = {"split70": 0.30, "split80": 0.20}

TEAM_WATERMARK = "GROUP_4"

WEKA_LABELS = {
    "remove": "Remove",
    "replace_missing": "ReplaceMissingValues",
    "ordinal": "Custom ordinal mapping",
    "discretize": "Discretize",
    "add_expression": "AddExpression",
    "normalize": "Normalize (reviewed, not applied)",
    "info_gain": 'AttributeSelection -E InfoGainAttributeEval -S "Ranker -N 12"',
    "j48": "J48 -C 0.25 -M 2",
    "cv": "-x",
    "split": "-split-percentage",
}


def ensure_project_dirs() -> None:
    """Create the generated-artifact directories if they do not exist."""
    for directory in (
        CLEANED_DIR,
        PROCESSED_DIR,
        REDUCED_DIR,
        RESULTS_DIR,
        FIGURES_DIR,
        PREVIEWS_DIR,
        REPORTS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)


def sample_rows() -> int | None:
    """Return the test/preview sample size from the environment, if set."""
    import os

    raw = os.environ.get("CREDIT_SCORE_SAMPLE_ROWS")
    if not raw:
        return None
    try:
        value = int(raw)
    except ValueError:
        return None
    return value if value > 0 else None
