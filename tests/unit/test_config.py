from pathlib import Path

from credit_score import config


def test_seed_is_fixed():
    assert config.SEED == 42


def test_target_and_identifiers():
    assert config.TARGET == "Credit_Score"
    assert "Customer_ID" in config.ID_COLUMNS
    assert "SSN" in config.ID_COLUMNS


def test_sentinels_include_weka_placeholders():
    assert {"", "NA", "_", "_______"}.issubset(set(config.SENTINELS))


def test_ordinal_mappings():
    assert config.ORDINAL_MAPS["Credit_Mix"] == {"Bad": 0, "Standard": 1, "Good": 2}
    assert config.ORDINAL_MAPS["Payment_of_Min_Amount"] == {"No": 0, "Yes": 1}


def test_domain_rules_are_bounded():
    assert config.DOMAIN_RULES["Age"] == (18, 100)
    assert config.DOMAIN_RULES["Interest_Rate"] == (0, 50)
    assert config.DOMAIN_RULES["Credit_Utilization_Ratio"] == (0, 100)


def test_watermark_and_class_order():
    assert config.TEAM_WATERMARK == "GROUP_4"
    assert set(config.CLASS_ORDER) == {"Good", "Poor", "Standard"}


def test_source_paths_exist():
    assert config.TRAIN_PATH == config.ROOT / "data" / "train.csv"
    assert config.TRAIN_PATH.exists()
    assert config.TEST_PATH.exists()


def test_artifact_paths_are_under_artifacts(tmp_path: Path):
    assert config.ARTIFACTS_DIR.name == "artifacts"
    assert config.CLEANED_PATH.parent == config.ARTIFACTS_DIR / "cleaned"
    assert config.PROCESSED_PATH.parent == config.ARTIFACTS_DIR / "processed"
    assert config.REDUCED_PATH.parent == config.ARTIFACTS_DIR / "reduced"
