import pandas as pd

from credit_score.arff_io import read_arff, write_arff


def test_arff_io_handles_nominal_values_with_commas(tmp_path):
    frame = pd.DataFrame(
        {
            "Type_of_Loan": ["Auto Loan, Personal Loan", "Home Equity Loan", None],
            "Credit_Score": ["Good", "Poor", "Standard"],
        }
    )
    path = tmp_path / "loans.arff"
    write_arff(frame, path, "loans")
    loaded = read_arff(path)
    assert loaded.loc[0, "Type_of_Loan"] == "Auto Loan, Personal Loan"
    assert loaded["Type_of_Loan"].isna().sum() == 1
