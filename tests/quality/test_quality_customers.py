import pandas as pd
import pytest

from quality.customers import validate_customers


@pytest.fixture
def customers_df():
    """Data dummy customers untuk pengujian quality gate."""
    return pd.DataFrame(
        {
            "customer_id": ["C001", "C002", "C003"],
            "customer_unique_id": ["U001", "U002", "U003"],
            "customer_zip_code_prefix": ["12345", "54321", "01234"],
            "customer_city": ["sao paulo", "rio de janeiro", "curitiba"],
            "customer_state": ["SP", "RJ", "PR"],
        }
    )


def test_all_valid_data(customers_df):
    clean_df, quarantine_df, report = validate_customers(customers_df)

    assert len(clean_df) == 3
    assert quarantine_df.empty
    assert all(rule["violations"] == 0 for rule in report)


def test_customer_id_null(customers_df):
    customers_df.loc[0, "customer_id"] = ""

    clean_df, quarantine_df, report = validate_customers(customers_df)

    assert len(quarantine_df) == 1
    assert quarantine_df.iloc[0]["reason"] == "customer_id_null"
    assert len(clean_df) == 2


def test_customer_id_duplicate(customers_df):
    customers_df.loc[1, "customer_id"] = "C001"

    clean_df, quarantine_df, report = validate_customers(customers_df)

    # Kedua baris dengan ID duplikat harus dikarantina
    assert len(quarantine_df) == 2
    assert len(clean_df) == 1


def test_customer_unique_id_null(customers_df):
    customers_df.loc[0, "customer_unique_id"] = ""

    clean_df, quarantine_df, report = validate_customers(customers_df)

    assert len(quarantine_df) == 1
    assert "customer_unique_id_null" in quarantine_df.iloc[0]["reason"]


def test_invalid_zip_code(customers_df):
    customers_df.loc[0, "customer_zip_code_prefix"] = "1234"

    clean_df, quarantine_df, report = validate_customers(customers_df)

    assert len(quarantine_df) == 1
    assert "invalid_zip_code" in quarantine_df.iloc[0]["reason"]


def test_soft_rule_city_empty(customers_df):
    customers_df.loc[0, "customer_city"] = ""

    clean_df, quarantine_df, report = validate_customers(customers_df)

    assert len(clean_df) == 3
    assert quarantine_df.empty

    city_rule = next(
        rule for rule in report if rule["rule_name"] == "customer_city_empty"
    )

    assert city_rule["violations"] == 1


def test_multiple_hard_violations(customers_df):
    customers_df.loc[0, "customer_id"] = ""
    customers_df.loc[0, "customer_zip_code_prefix"] = "1234"

    clean_df, quarantine_df, report = validate_customers(customers_df)

    reasons = quarantine_df.iloc[0]["reason"]

    assert "customer_id_null" in reasons
    assert "invalid_zip_code" in reasons
    assert len(clean_df) == 2


def test_gate_does_not_modify_source(customers_df):
    original = customers_df.copy(deep=True)

    validate_customers(customers_df)

    pd.testing.assert_frame_equal(customers_df, original)


def test_soft_rule_state_empty(customers_df):
    customers_df.loc[0, "customer_state"] = ""

    clean_df, quarantine_df, report = validate_customers(customers_df)

    assert len(clean_df) == 3
    assert quarantine_df.empty

    state_rule = next(
        rule for rule in report if rule["rule_name"] == "customer_state_empty"
    )

    assert state_rule["violations"] == 1


def test_report_accuracy(customers_df):
    customers_df.loc[0, "customer_id"] = ""
    customers_df.loc[1, "customer_zip_code_prefix"] = "1234"
    customers_df.loc[2, "customer_city"] = ""

    _, quarantine_df, report = validate_customers(customers_df)

    report_dict = {rule["rule_name"]: rule["violations"] for rule in report}

    assert report_dict["customer_id_null"] == 1
    assert report_dict["invalid_zip_code"] == 1
    assert report_dict["customer_city_empty"] == 1
    assert len(quarantine_df) == 2


def test_quarantine_reason_combined(customers_df):
    customers_df.loc[0, "customer_id"] = ""
    customers_df.loc[0, "customer_zip_code_prefix"] = "1234"

    _, quarantine_df, _ = validate_customers(customers_df)

    reason = quarantine_df.iloc[0]["reason"]

    assert reason == "customer_id_null;invalid_zip_code"
