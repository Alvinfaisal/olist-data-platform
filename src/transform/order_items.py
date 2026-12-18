import pandas as pd


def transform_order_items(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    # 1. Validasi kolom sumber
    required_columns = [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    data = data[required_columns].copy()

    # 2. Standardisasi string
    string_columns = ["order_id", "product_id", "seller_id"]

    for col in string_columns:
        data[col] = data[col].astype("string").str.strip()

    # 3. Konversi tipe data
    data["order_item_id"] = pd.to_numeric(
        data["order_item_id"], errors="coerce"
    ).astype("Int64")

    data["shipping_limit_date"] = pd.to_datetime(
        data["shipping_limit_date"], errors="coerce"
    )

    data["price"] = pd.to_numeric(data["price"], errors="coerce").astype("Float64")

    data["freight_value"] = pd.to_numeric(
        data["freight_value"], errors="coerce"
    ).astype("Float64")

    # 4. Data Quality Flags
    data["dq_invalid_price"] = data["price"].isna() | (data["price"] <= 0)

    data["dq_invalid_freight"] = data["freight_value"].isna() | (
        data["freight_value"] < 0
    )

    data["dq_missing_shipping_limit"] = data["shipping_limit_date"].isna()

    # 5. Derived columns

    # item_total_value
    data["item_total_value"] = data["price"] + data["freight_value"]

    # freight_ratio
    data["freight_ratio"] = data["freight_value"] / data["price"]

    # high_freight_flag
    data["high_freight_flag"] = data["freight_ratio"] > 0.5

    return data
