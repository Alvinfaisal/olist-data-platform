import pandas as pd
import pytest

from src.transform.product_category_translation import (
    transform_category_translation,
)
from src.quality.product_category_translation import (
    validate_category_translation,
)


def sample_categories():
    return pd.DataFrame(
        {
            "product_category_name": [
                "beleza_saude",
                "informatica_acessorios",
                "esporte_lazer",
            ],
            "product_category_name_english": [
                "health_beauty",
                "computers_accessories",
                "sports_leisure",
            ],
        }
    )


def prepare_data(df):
    transformed = transform_category_translation(df)
    return validate_category_translation(transformed)


def test_transform_category_translation():
    df = sample_categories()

    result = transform_category_translation(df)

    assert len(result) == 3
    assert result.loc[0, "product_category_name"] == "beleza_saude"
    assert result.loc[0, "product_category_name_english"] == "health_beauty"


def test_bom_header_is_normalized():
    df = sample_categories()

    df = df.rename(columns={"product_category_name": "\ufeffproduct_category_name"})

    result = transform_category_translation(df)

    assert "product_category_name" in result.columns
    assert len(result) == 3


def test_whitespace_is_trimmed():
    df = sample_categories()

    df.loc[0, "product_category_name"] = "  beleza_saude  "
    df.loc[0, "product_category_name_english"] = " health_beauty "

    result = transform_category_translation(df)

    assert result.loc[0, "product_category_name"] == "beleza_saude"
    assert result.loc[0, "product_category_name_english"] == "health_beauty"


def test_valid_categories_pass():
    df = sample_categories()

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 3
    assert len(quarantine) == 0


@pytest.mark.parametrize(
    "column, rule_name",
    [
        ("product_category_name", "portuguese_category_null"),
        ("product_category_name_english", "english_category_null"),
    ],
)
def test_missing_category_is_quarantined(column, rule_name):
    df = sample_categories()
    df.loc[0, column] = None

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 2
    assert len(quarantine) == 1

    violations = {item["rule_name"]: item["violations"] for item in report}

    assert violations[rule_name] == 1


def test_duplicate_portuguese_category_is_quarantined():
    df = sample_categories()

    # Dua baris memiliki kunci Portugis yang sama.
    df.loc[1, "product_category_name"] = "beleza_saude"

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 1
    assert len(quarantine) == 2

    violations = {item["rule_name"]: item["violations"] for item in report}

    assert violations["portuguese_category_duplicate"] == 2


def test_shared_english_translation_is_soft_rule():
    df = sample_categories()

    # Dua kategori Portugis berbeda menggunakan terjemahan sama.
    df.loc[1, "product_category_name_english"] = "health_beauty"

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 3
    assert len(quarantine) == 0

    violations = {item["rule_name"]: item["violations"] for item in report}

    assert violations["english_translation_shared"] == 2


def test_missing_required_column_raises_error():
    df = sample_categories().drop(columns=["product_category_name_english"])

    with pytest.raises(ValueError):
        transform_category_translation(df)
