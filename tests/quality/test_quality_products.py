import pandas as pd
import pytest

from src.quality.products import validate_products


def sample_products():
    return pd.DataFrame(
        {
            "product_id": ["product_01", "product_02"],
            "product_category_name": ["electronics", "furniture"],
            "product_name_lenght": [50, 40],
            "product_description_lenght": [200, 150],
            "product_photos_qty": [3, 2],
            "product_weight_g": [1000, 2000],
            "product_length_cm": [20, 30],
            "product_height_cm": [10, 15],
            "product_width_cm": [5, 10],
        }
    )


def test_all_valid_data():
    df = sample_products()

    clean, quarantine, report = validate_products(df)

    assert len(clean) == 2
    assert quarantine.empty
    assert all(item["violations"] == 0 for item in report)


@pytest.mark.parametrize(
    "column,value,rule",
    [
        ("product_id", None, "product_id_null"),
        ("product_weight_g", 0, "invalid_weight"),
        ("product_weight_g", -100, "invalid_weight"),
        ("product_length_cm", 0, "invalid_dimensions"),
        ("product_height_cm", -5, "invalid_dimensions"),
        ("product_name_lenght", -1, "invalid_name_length"),
        ("product_description_lenght", -1, "invalid_description_length"),
        ("product_photos_qty", -1, "invalid_photos_qty"),
    ],
)
def test_hard_rule_violations(column, value, rule):
    df = sample_products()
    df.loc[0, column] = value

    clean, quarantine, report = validate_products(df)

    assert len(quarantine) == 1
    assert len(clean) == 1
    assert rule in quarantine.iloc[0]["reason"]


@pytest.mark.parametrize(
    "column,value,rule",
    [
        ("product_category_name", None, "product_category_missing"),
        ("product_category_name", "", "product_category_missing"),
        ("product_name_lenght", None, "product_name_length_missing"),
        ("product_description_lenght", None, "product_description_length_missing"),
        ("product_photos_qty", None, "product_photos_qty_missing"),
        ("product_weight_g", None, "product_weight_missing"),
        ("product_length_cm", None, "product_length_missing"),
        ("product_height_cm", None, "product_height_missing"),
        ("product_width_cm", None, "product_width_missing"),
    ],
)
def test_soft_rule_violations(column, value, rule):
    df = sample_products()
    df.loc[0, column] = value

    clean, quarantine, report = validate_products(df)

    assert len(clean) == 2
    assert quarantine.empty

    matching_rule = next(item for item in report if item["rule_name"] == rule)

    assert matching_rule["violations"] == 1
    assert matching_rule["rule_type"] == "soft"


def test_product_id_duplicate():
    df = sample_products()
    df.loc[1, "product_id"] = "product_01"

    clean, quarantine, report = validate_products(df)

    assert quarantine["product_id"].tolist() == [
        "product_01",
        "product_01",
    ]

    assert clean.empty


def test_multiple_hard_violations():
    df = sample_products()

    df.loc[0, "product_id"] = None
    df.loc[0, "product_weight_g"] = 0
    df.loc[0, "product_length_cm"] = -10

    clean, quarantine, report = validate_products(df)

    reason = quarantine.iloc[0]["reason"]

    assert "product_id_null" in reason
    assert "invalid_weight" in reason
    assert "invalid_dimensions" in reason


def test_soft_and_hard_violation_together():
    df = sample_products()

    df.loc[0, "product_category_name"] = None
    df.loc[0, "product_weight_g"] = 0

    clean, quarantine, report = validate_products(df)

    assert len(quarantine) == 1
    assert len(clean) == 1

    assert "invalid_weight" in quarantine.iloc[0]["reason"]


def test_report_accuracy():
    df = sample_products()

    df.loc[0, "product_weight_g"] = 0
    df.loc[1, "product_category_name"] = None

    clean, quarantine, report = validate_products(df)

    report_dict = {item["rule_name"]: item for item in report}

    assert report_dict["invalid_weight"]["violations"] == 1
    assert report_dict["invalid_weight"]["rule_type"] == "hard"

    assert report_dict["product_category_missing"]["violations"] == 1
    assert report_dict["product_category_missing"]["rule_type"] == "soft"


def test_gate_does_not_modify_source():
    df = sample_products()
    original_df = df.copy(deep=True)

    validate_products(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_missing_required_column():
    df = sample_products().drop(columns=["product_id"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_products(df)
