import pandas as pd
import pytest

from src.transform.sellers import transform_sellers


def sample_sellers():
    return pd.DataFrame(
        {
            "seller_id": ["seller_01", "seller_02"],
            "seller_zip_code_prefix": [" 12345 ", "54321"],
            "seller_city": [" sao paulo ", "rio de janeiro"],
            "seller_state": [" sp ", "rj"],
            "extra_column": ["data_1", "data_2"],
        }
    )


def test_transform_valid_data():
    df = sample_sellers()

    result = transform_sellers(df)

    assert len(result) == 2

    assert result["seller_id"].tolist() == [
        "seller_01",
        "seller_02",
    ]

    assert result["seller_zip_code_prefix"].tolist() == [
        "12345",
        "54321",
    ]

    assert result["seller_city"].tolist() == [
        "sao paulo",
        "rio de janeiro",
    ]

    assert "extra_column" not in result.columns


def test_transform_string_data_types():
    df = sample_sellers()

    result = transform_sellers(df)

    string_columns = [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
        "seller_location",
    ]

    for col in string_columns:
        assert isinstance(result[col].dtype, pd.StringDtype)


def test_transform_removes_whitespace():
    df = sample_sellers()

    result = transform_sellers(df)

    assert result.loc[0, "seller_zip_code_prefix"] == "12345"
    assert result.loc[0, "seller_city"] == "sao paulo"
    assert result.loc[0, "seller_state"] == "sp"


def test_transform_creates_quality_flags():
    df = sample_sellers()

    result = transform_sellers(df)

    flag_columns = [
        "dq_invalid_zip_prefix",
        "dq_missing_city",
        "dq_missing_state",
        "dq_missing_zip_code",
    ]

    for col in flag_columns:
        assert col in result.columns
        assert pd.api.types.is_bool_dtype(result[col])
        assert not result[col].any()


def test_transform_invalid_zip_prefix():
    df = pd.DataFrame(
        {
            "seller_id": ["seller_01", "seller_02"],
            "seller_zip_code_prefix": ["1234", "ABCDE"],
            "seller_city": ["city_a", "city_b"],
            "seller_state": ["SP", "RJ"],
        }
    )

    result = transform_sellers(df)

    assert result["dq_invalid_zip_prefix"].tolist() == [
        True,
        True,
    ]


def test_transform_missing_values():
    df = pd.DataFrame(
        {
            "seller_id": ["seller_01", "seller_02"],
            "seller_zip_code_prefix": [None, "12345"],
            "seller_city": [None, "city_b"],
            "seller_state": ["SP", None],
        }
    )

    result = transform_sellers(df)

    assert result["dq_invalid_zip_prefix"].tolist() == [
        True,
        False,
    ]

    assert result["dq_missing_zip_code"].tolist() == [
        True,
        False,
    ]

    assert result["dq_missing_city"].tolist() == [
        True,
        False,
    ]

    assert result["dq_missing_state"].tolist() == [
        False,
        True,
    ]


def test_transform_creates_seller_location():
    df = pd.DataFrame(
        {
            "seller_id": ["seller_01", "seller_02"],
            "seller_zip_code_prefix": ["12345", "54321"],
            "seller_city": ["sao paulo", None],
            "seller_state": ["SP", None],
        }
    )

    result = transform_sellers(df)

    assert result["seller_location"].tolist() == [
        "sao paulo, SP",
        "unknown, unknown",
    ]


@pytest.mark.parametrize(
    "missing_column",
    [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
    ],
)
def test_transform_missing_required_columns(missing_column):
    df = sample_sellers()

    df = df.drop(columns=[missing_column])

    with pytest.raises(ValueError, match="Missing required columns"):
        transform_sellers(df)


def test_transform_does_not_modify_source():
    df = sample_sellers()
    original_df = df.copy(deep=True)

    transform_sellers(df)

    pd.testing.assert_frame_equal(df, original_df)


def test_transform_empty_dataframe():
    df = pd.DataFrame(
        columns=[
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state",
        ]
    )

    result = transform_sellers(df)

    assert result.empty
    assert "seller_location" in result.columns
    assert "dq_invalid_zip_prefix" in result.columns
