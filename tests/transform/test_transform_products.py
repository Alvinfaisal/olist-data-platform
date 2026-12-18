import pandas as pd
import pytest

from src.transform.products import transform_products


def sample_products():
    return pd.DataFrame(
        {
            "product_id": ["product_01", "product_02"],
            "product_category_name": [" electronics ", " furniture "],
            "product_name_lenght": ["50", "40"],
            "product_description_lenght": ["200", "150"],
            "product_photos_qty": ["3", "0"],
            "product_weight_g": ["1000", "2000"],
            "product_length_cm": ["20", "30"],
            "product_height_cm": ["10", "15"],
            "product_width_cm": ["5", "10"],
            "extra_column": ["extra_1", "extra_2"],
        }
    )


def test_transform_valid_data():
    df = sample_products()

    result = transform_products(df)

    assert len(result) == 2
    assert "extra_column" not in result.columns
    assert result["product_id"].tolist() == [
        "product_01",
        "product_02",
    ]


def test_transform_numeric_data_types():
    df = sample_products()

    result = transform_products(df)

    numeric_columns = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ]

    for col in numeric_columns:
        assert result[col].dtype == pd.Int64Dtype()


def test_transform_string_data_types():
    df = sample_products()

    result = transform_products(df)

    assert isinstance(
        result["product_id"].dtype,
        pd.StringDtype,
    )

    assert isinstance(
        result["product_category_name"].dtype,
        pd.StringDtype,
    )


def test_transform_removes_whitespace():
    df = sample_products()

    result = transform_products(df)

    assert result.loc[0, "product_category_name"] == "electronics"
    assert result.loc[1, "product_category_name"] == "furniture"


def test_transform_creates_quality_flags():
    df = sample_products()

    result = transform_products(df)

    flag_columns = [
        "dq_missing_category",
        "dq_missing_name_length",
        "dq_missing_description_length",
        "dq_missing_photos_qty",
        "dq_missing_weight",
        "dq_missing_length",
        "dq_missing_height",
        "dq_missing_width",
        "dq_incomplete_dimensions",
        "dq_invalid_dimensions",
        "dq_invalid_weight",
    ]

    for col in flag_columns:
        assert col in result.columns
        assert pd.api.types.is_bool_dtype(result[col])
        assert not result[col].any()


def test_transform_missing_values():
    df = pd.DataFrame(
        {
            "product_id": ["product_01"],
            "product_category_name": [None],
            "product_name_lenght": [None],
            "product_description_lenght": ["100"],
            "product_photos_qty": [None],
            "product_weight_g": [None],
            "product_length_cm": ["20"],
            "product_height_cm": [None],
            "product_width_cm": ["10"],
        }
    )

    result = transform_products(df)

    assert result.loc[0, "dq_missing_category"]
    assert result.loc[0, "dq_missing_name_length"]
    assert result.loc[0, "dq_missing_photos_qty"]
    assert result.loc[0, "dq_missing_weight"]
    assert result.loc[0, "dq_missing_height"]
    assert result.loc[0, "dq_incomplete_dimensions"]


def test_transform_invalid_dimensions():
    df = pd.DataFrame(
        {
            "product_id": ["product_01", "product_02"],
            "product_category_name": ["category_a", "category_b"],
            "product_name_lenght": ["50", "40"],
            "product_description_lenght": ["100", "150"],
            "product_photos_qty": ["2", "3"],
            "product_weight_g": ["1000", "1000"],
            "product_length_cm": ["0", "20"],
            "product_height_cm": ["10", "-5"],
            "product_width_cm": ["5", "10"],
        }
    )

    result = transform_products(df)

    assert result["dq_invalid_dimensions"].tolist() == [
        True,
        True,
    ]


def test_transform_invalid_weight():
    df = pd.DataFrame(
        {
            "product_id": ["product_01", "product_02"],
            "product_category_name": ["category_a", "category_b"],
            "product_name_lenght": ["50", "40"],
            "product_description_lenght": ["100", "150"],
            "product_photos_qty": ["2", "3"],
            "product_weight_g": ["0", "-100"],
            "product_length_cm": ["20", "20"],
            "product_height_cm": ["10", "10"],
            "product_width_cm": ["5", "5"],
        }
    )

    result = transform_products(df)

    assert result["dq_invalid_weight"].tolist() == [
        True,
        True,
    ]


def test_transform_creates_photo_flag():
    df = sample_products()

    result = transform_products(df)

    assert result["has_product_photo"].tolist() == [
        True,
        False,
    ]


def test_transform_photo_flag_with_missing_value():
    df = sample_products()
    df.loc[0, "product_photos_qty"] = None

    result = transform_products(df)

    assert result.loc[0, "has_product_photo"] == False


def test_transform_calculates_product_volume():
    df = sample_products()

    result = transform_products(df)

    assert result["product_volume_cm3"].tolist() == [
        1000,
        4500,
    ]


@pytest.mark.parametrize(
    "missing_column",
    [
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
)
def test_transform_missing_required_columns(missing_column):
    df = sample_products()
    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match="Missing required columns"):
        transform_products(df)


def test_transform_invalid_numeric_value():
    df = sample_products()
    df.loc[0, "product_weight_g"] = "invalid"

    with pytest.raises(ValueError):
        transform_products(df)


def test_transform_does_not_modify_source():
    df = sample_products()
    original_df = df.copy(deep=True)

    transform_products(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_transform_empty_dataframe():
    df = pd.DataFrame(
        columns=[
            "product_id",
            "product_category_name",
            "product_name_lenght",
            "product_description_lenght",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ]
    )

    result = transform_products(df)

    assert result.empty
    assert "product_volume_cm3" in result.columns
    assert "dq_invalid_dimensions" in result.columns


def test_transform_weight_not_included_in_dimensions():
    df = sample_products()

    df.loc[0, "product_weight_g"] = "0"

    result = transform_products(df)

    assert result.loc[0, "dq_invalid_weight"]
    assert not result.loc[0, "dq_invalid_dimensions"]
    assert not result.loc[0, "dq_incomplete_dimensions"]
