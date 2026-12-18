
import pandas as pd
import pytest

from src.quality.orders import validate_orders


def sample_orders():
    return pd.DataFrame({
        "order_id": ["order_01", "order_02"],
        "customer_id": ["customer_01", "customer_02"],
        "order_status": ["delivered", "shipped"],
        "order_purchase_timestamp": pd.to_datetime([
            "2018-01-01 10:00:00",
            "2018-01-02 10:00:00",
        ]),
        "order_approved_at": pd.to_datetime([
            "2018-01-01 11:00:00",
            "2018-01-02 11:00:00",
        ]),
        "order_delivered_carrier_date": pd.to_datetime([
            "2018-01-02 10:00:00",
            None,
        ]),
        "order_delivered_customer_date": pd.to_datetime([
            "2018-01-05 10:00:00",
            None,
        ]),
        "order_estimated_delivery_date": pd.to_datetime([
            "2018-01-06 10:00:00",
            "2018-01-10 10:00:00",
        ]),
        "dq_carrier_before_approved": [False, False],
        "dq_customer_before_carrier": [False, False],
        "dq_delivered_without_customer_date": [False, False],
    })


def test_all_valid_data():
    df = sample_orders()

    clean, quarantine, report = validate_orders(df)

    assert len(clean) == 2
    assert quarantine.empty


@pytest.mark.parametrize(
    "column,value,rule",
    [
        ("order_id", None, "order_id_null"),
        ("customer_id", None, "customer_id_null"),
        ("order_purchase_timestamp", None, "purchase_timestamp_missing"),
        ("order_status", "unknown_status", "invalid_order_status"),
    ],
)
def test_hard_rule_violations(column, value, rule):
    df = sample_orders()
    df.loc[0, column] = value

    clean, quarantine, report = validate_orders(df)

    assert len(quarantine) == 1
    assert rule in quarantine.iloc[0]["reason"]


def test_duplicate_order_id():
    df = sample_orders()
    df.loc[1, "order_id"] = "order_01"

    clean, quarantine, report = validate_orders(df)

    assert len(quarantine) == 2
    assert clean.empty


def test_soft_rule_does_not_quarantine():
    df = sample_orders()
    df.loc[0, "dq_carrier_before_approved"] = True

    clean, quarantine, report = validate_orders(df)

    assert len(clean) == 2
    assert quarantine.empty

    result = next(
        item for item in report
        if item["rule_name"] == "carrier_before_approved"
    )

    assert result["violations"] == 1
    assert result["rule_type"] == "soft"


def test_multiple_hard_violations():
    df = sample_orders()
    df.loc[0, "order_id"] = None
    df.loc[0, "customer_id"] = None

    clean, quarantine, report = validate_orders(df)

    reason = quarantine.iloc[0]["reason"]

    assert "order_id_null" in reason
    assert "customer_id_null" in reason


def test_gate_does_not_modify_source():
    df = sample_orders()
    original = df.copy(deep=True)

    validate_orders(df)

    pd.testing.assert_frame_equal(df, original)


def test_missing_required_column():
    df = sample_orders().drop(columns=["order_id"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_orders(df)
