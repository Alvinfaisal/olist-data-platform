import pandas as pd
import pytest

from src.quality.order_payments import validate_order_payments


def sample_payments():
    return pd.DataFrame(
        {
            "order_id": ["order_01", "order_01"],
            "payment_sequential": pd.Series([1, 2], dtype="Int64"),
            "payment_type": ["credit_card", "voucher"],
            "payment_installments": pd.Series([2, 1], dtype="Int64"),
            "payment_value": pd.Series([100.0, 50.0], dtype="Float64"),
            "dq_zero_payment": [False, False],
            "dq_invalid_payment_value": [False, False],
            "dq_not_defined_payment_type": [False, False],
            "dq_invalid_installments": [False, False],
        }
    )


def test_all_valid_data():
    clean, quarantine, report = validate_order_payments(sample_payments())
    assert len(clean) == 2
    assert quarantine.empty


@pytest.mark.parametrize(
    "column,value,rule",
    [
        ("order_id", None, "order_id_null"),
        ("payment_sequential", pd.NA, "payment_sequential_null"),
        ("dq_invalid_payment_value", True, "invalid_payment_value"),
        ("dq_invalid_installments", True, "invalid_installments"),
    ],
)
def test_hard_rule_violations(column, value, rule):
    df = sample_payments()
    df.loc[0, column] = value

    clean, quarantine, report = validate_order_payments(df)

    assert len(quarantine) == 1
    assert rule in quarantine.iloc[0]["reason"]


def test_duplicate_payment_sequential():
    df = sample_payments()
    df.loc[1, "payment_sequential"] = 1

    clean, quarantine, report = validate_order_payments(df)

    assert len(quarantine) == 2
    assert clean.empty


def test_soft_rule_does_not_quarantine():
    df = sample_payments()
    df.loc[0, "dq_zero_payment"] = True
    df.loc[1, "dq_not_defined_payment_type"] = True

    clean, quarantine, report = validate_order_payments(df)

    assert len(clean) == 2
    assert quarantine.empty


def test_gate_does_not_modify_source():
    df = sample_payments()
    original = df.copy(deep=True)

    validate_order_payments(df)

    pd.testing.assert_frame_equal(df, original)


def test_missing_required_column():
    df = sample_payments().drop(columns=["order_id"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_order_payments(df)
