
import pandas as pd


def transform_category_translation(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    # Antisipasi BOM pada header CSV.
    data.columns = (
        data.columns
        .str.replace("^\ufeff", "", regex=True)
        .str.strip()
    )

    required_columns = [
        "product_category_name",
        "product_category_name_english",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data = data[required_columns].copy()

    # Normalisasi teks kategori.
    for col in required_columns:
        data[col] = (
            data[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    # Quality flags.
    data["dq_missing_category_name"] = (
        data["product_category_name"].isna()
    )

    data["dq_missing_english_name"] = (
        data["product_category_name_english"].isna()
    )

    return data
