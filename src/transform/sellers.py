import pandas as pd


def transform_sellers(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    # 1. Validasi kolom sumber
    required_columns = [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    data = data[required_columns].copy()

    # 2. Standardisasi string
    string_columns = required_columns

    for col in string_columns:
        data[col] = data[col].astype("string").str.strip()

    # 3. Data Quality Flags
    data["dq_invalid_zip_prefix"] = data["seller_zip_code_prefix"].isna() | ~data[
        "seller_zip_code_prefix"
    ].str.fullmatch(r"\d{5}", na=False)

    data["dq_missing_city"] = data["seller_city"].isna()

    data["dq_missing_state"] = data["seller_state"].isna()

    data["dq_missing_zip_code"] = data["seller_zip_code_prefix"].isna()

    # 4. Derived Columns
    data["seller_location"] = (
        data["seller_city"].fillna("unknown")
        + ", "
        + data["seller_state"].fillna("unknown")
    )

    return data
