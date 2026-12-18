import pandas as pd
import pytest

from src.quality.sellers import validate_sellers


@pytest.fixture
def sellers_df():
    return pd.DataFrame(
        {
            "seller_id": ["S001", "S002", "S003"],
            "seller_zip_code_prefix": ["12345", "54321", "67890"],
            "seller_city": ["sao paulo", "rio de janeiro", "campinas"],
            "seller_state": ["SP", "RJ", "SP"],
        }
    )


def test_all_valid_data(sellers_df):
    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    assert len(clean_df) == 3
    assert len(quarantine_df) == 0


def test_seller_id_null(sellers_df):
    sellers_df.loc[0, "seller_id"] = None

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    assert len(quarantine_df) == 1
    assert "seller_id_null" in quarantine_df.iloc[0]["reason"]


def test_seller_id_duplicate(sellers_df):
    sellers_df.loc[1, "seller_id"] = "S001"

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    assert len(quarantine_df) == 2
    assert all("seller_id_duplicate" in reason for reason in quarantine_df["reason"])


def test_invalid_zip_code(sellers_df):
    sellers_df.loc[0, "seller_zip_code_prefix"] = "ABCDE"

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    assert len(quarantine_df) == 1
    assert "invalid_zip_code" in quarantine_df.iloc[0]["reason"]


def test_soft_rule_city_empty(sellers_df):
    sellers_df.loc[0, "seller_city"] = ""

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    assert len(clean_df) == 3
    assert len(quarantine_df) == 0

    city_rule = next(
        rule for rule in report if rule["rule_name"] == "seller_city_empty"
    )

    assert city_rule["violations"] == 1


def test_soft_rule_state_empty(sellers_df):
    sellers_df.loc[0, "seller_state"] = None

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    assert len(clean_df) == 3
    assert len(quarantine_df) == 0

    state_rule = next(
        rule for rule in report if rule["rule_name"] == "seller_state_empty"
    )

    assert state_rule["violations"] == 1


def test_multiple_hard_violations(sellers_df):
    sellers_df.loc[0, "seller_id"] = None
    sellers_df.loc[1, "seller_zip_code_prefix"] = "ABCDE"

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    assert len(quarantine_df) == 2
    assert len(clean_df) == 1


def test_gate_does_not_modify_source(sellers_df):
    original = sellers_df.copy(deep=True)

    validate_sellers(sellers_df)

    pd.testing.assert_frame_equal(sellers_df, original)


def test_report_accuracy(sellers_df):
    sellers_df.loc[0, "seller_id"] = None
    sellers_df.loc[1, "seller_city"] = ""

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    violations = {rule["rule_name"]: rule["violations"] for rule in report}

    assert violations["seller_id_null"] == 1
    assert violations["seller_city_empty"] == 1
    assert len(quarantine_df) == 1


def test_quarantine_reason_combined(sellers_df):
    sellers_df.loc[0, "seller_id"] = None
    sellers_df.loc[0, "seller_zip_code_prefix"] = "ABCDE"

    clean_df, quarantine_df, report = validate_sellers(sellers_df)

    reason = quarantine_df.iloc[0]["reason"]

    assert "seller_id_null" in reason
    assert "invalid_zip_code" in reason
