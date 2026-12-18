import pandas as pd
import pytest

from src.quality.order_items import validate_order_items


def sample_order_items():
    return pd.DataFrame(
        {
            "order_id": ["order_01", "order_01"],
            "order_item_id": pd.Series([1, 2], dtype="Int64"),
            "product_id": ["product_01", "product_02"],
            "seller_id": ["seller_01", "seller_02"],
            "price": pd.Series([100.0, 200.0], dtype="Float64"),
            "freight_value": pd.Series([10.0, 20.0], dtype="Float64"),
            "shipping_limit_date": pd.to_datetime(["2018-01-02", "2018-01-03"]),
            "dq_invalid_price": [False, False],
            "dq_invalid_freight": [False, False],
            "dq_missing_shipping_limit": [False, False],
        }
    )


def test_all_valid_data():
    clean, quarantine, report = validate_order_items(sample_order_items())

    assert len(clean) == 2
    assert quarantine.empty


@pytest.mark.parametrize(
    "column,value,rule",
    [
        ("order_id", None, "order_id_null"),
        ("order_item_id", pd.NA, "order_item_id_null"),
        ("product_id", None, "product_id_null"),
        ("seller_id", None, "seller_id_null"),
        ("dq_invalid_price", True, "invalid_price"),
        ("dq_invalid_freight", True, "invalid_freight"),
    ],
)
def test_hard_rule_violations(column, value, rule):
    df = sample_order_items()
    df.loc[0, column] = value

    clean, quarantine, report = validate_order_items(df)

    assert len(quarantine) == 1
    assert rule in quarantine.iloc[0]["reason"]


def test_duplicate_order_item():
    df = sample_order_items()
    df.loc[1, "order_item_id"] = 1

    clean, quarantine, report = validate_order_items(df)

    assert len(quarantine) == 2
    assert clean.empty


def test_soft_rule_does_not_quarantine():
    df = sample_order_items()
    df.loc[0, "dq_missing_shipping_limit"] = True

    clean, quarantine, report = validate_order_items(df)

    assert len(clean) == 2
    assert quarantine.empty

    result = next(
        item for item in report if item["rule_name"] == "missing_shipping_limit_date"
    )

    assert result["violations"] == 1
    assert result["rule_type"] == "soft"


def test_gate_does_not_modify_source():
    df = sample_order_items()
    original = df.copy(deep=True)

    validate_order_items(df)

    pd.testing.assert_frame_equal(df, original)


def test_missing_required_column():
    df = sample_order_items().drop(columns=["order_id"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_order_items(df)
