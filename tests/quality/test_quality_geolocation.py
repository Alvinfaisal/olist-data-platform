import pandas as pd
import pytest

from src.transform.geolocation import transform_geolocation
from src.quality.geolocation import validate_geolocation


def sample_geolocation():
    return pd.DataFrame(
        {
            "geolocation_zip_code_prefix": [
                "01001",
                "01002",
                "01001",
            ],
            "geolocation_lat": [
                "-23.5505",
                "40.7128",
                "-23.5505",
            ],
            "geolocation_lng": [
                "-46.6333",
                "-74.0060",
                "-46.6333",
            ],
            "geolocation_city": [
                "sao paulo",
                "new york",
                "sao paulo",
            ],
            "geolocation_state": [
                "SP",
                "NY",
                "SP",
            ],
        }
    )


def prepare_data(df):
    transformed = transform_geolocation(df)
    return validate_geolocation(transformed)


def test_transform_geolocation_data():
    df = sample_geolocation()

    result = transform_geolocation(df)

    assert len(result) == 3
    assert str(result["geolocation_zip_code_prefix"].dtype) == "string"
    assert result["geolocation_lat"].dtype == "Float64"
    assert result["geolocation_lng"].dtype == "Float64"


def test_leading_zero_zip_prefix_is_preserved():
    df = sample_geolocation()

    result = transform_geolocation(df)

    assert result.loc[0, "geolocation_zip_code_prefix"] == "01001"


def test_valid_geolocation_pass():
    df = sample_geolocation().iloc[[0]].copy()

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 1
    assert len(quarantine) == 0


def test_invalid_records_are_quarantined():
    df = sample_geolocation().iloc[[0, 0, 0, 0]].copy()

    df = df.reset_index(drop=True)

    df.loc[0, "geolocation_zip_code_prefix"] = None
    df.loc[1, "geolocation_zip_code_prefix"] = "123"
    df.loc[2, "geolocation_lat"] = "invalid"
    df.loc[3, "geolocation_lng"] = "200"

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 0
    assert len(quarantine) == 4

    violations = {item["rule_name"]: item["violations"] for item in report}

    assert violations["zip_prefix_null"] == 1
    assert violations["zip_prefix_invalid"] == 1
    assert violations["latitude_invalid"] == 1
    assert violations["longitude_invalid"] == 1


def test_outside_brazil_is_soft_rule():
    df = sample_geolocation().iloc[[1]].copy()

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 1
    assert len(quarantine) == 0

    violations = {item["rule_name"]: item["violations"] for item in report}

    assert violations["coordinates_outside_brazil"] == 1


def test_duplicate_record_is_soft_rule():
    df = sample_geolocation().iloc[[0, 2]].copy()

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 2
    assert len(quarantine) == 0

    violations = {item["rule_name"]: item["violations"] for item in report}

    assert violations["exact_duplicate_record"] == 2


def test_missing_city_and_state_are_soft_rules():
    df = sample_geolocation().iloc[[0]].copy()

    df.loc[0, "geolocation_city"] = None
    df.loc[0, "geolocation_state"] = None

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 1
    assert len(quarantine) == 0

    violations = {item["rule_name"]: item["violations"] for item in report}

    assert violations["city_missing"] == 1
    assert violations["state_missing"] == 1


def test_missing_required_column_raises_error():
    df = sample_geolocation().drop(columns=["geolocation_state"])

    with pytest.raises(ValueError):
        transform_geolocation(df)
