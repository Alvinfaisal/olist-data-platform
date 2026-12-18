import pandas as pd


def transform_products(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    # 1. Validasi kolom sumber
    required_columns = [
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

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    data = data[required_columns].copy()

    # 2. Standardisasi string
    string_columns = ["product_id", "product_category_name"]

    for col in string_columns:
        data[col] = data[col].astype("string").str.strip()

    # 3. Konversi tipe data numerik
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
        data[col] = pd.to_numeric(data[col], errors="raise").astype("Int64")

    # 4. Data Quality Flags
    dimension_columns = ["product_length_cm", "product_height_cm", "product_width_cm"]

    data["dq_missing_category"] = data["product_category_name"].isna() | data[
        "product_category_name"
    ].eq("")

    data["dq_missing_name_length"] = data["product_name_lenght"].isna()

    data["dq_missing_description_length"] = data["product_description_lenght"].isna()

    data["dq_missing_photos_qty"] = data["product_photos_qty"].isna()

    data["dq_missing_weight"] = data["product_weight_g"].isna()

    data["dq_missing_length"] = data["product_length_cm"].isna()

    data["dq_missing_height"] = data["product_height_cm"].isna()

    data["dq_missing_width"] = data["product_width_cm"].isna()

    data["dq_incomplete_dimensions"] = data[dimension_columns].isna().any(axis=1)

    data["dq_invalid_dimensions"] = data[dimension_columns].le(0).any(axis=1)

    data["dq_invalid_weight"] = data["product_weight_g"].notna() & (
        data["product_weight_g"] <= 0
    )

    # 5. Derived columns

    data["has_product_photo"] = data["product_photos_qty"].fillna(0) > 0

    data["product_volume_cm3"] = (
        data["product_length_cm"] * data["product_height_cm"] * data["product_width_cm"]
    )
    return data
