import pandas as pd
import numpy as np
import copy

def transform_order_payments(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    required_columns = [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value"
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

    # 2. Standardisasi string
    string_columns = [
        "order_id",
        "payment_type"
    ]

    for col in string_columns:
        data[col] = (
            data[col]
            .astype("string")
            .str.strip()
        )

    # 3. Konversi tipe data
    data["payment_sequential"] = pd.to_numeric(
        data["payment_sequential"],
        errors="coerce"
    ).astype("Int64")

    data["payment_installments"] = pd.to_numeric(
        data["payment_installments"],
        errors="coerce"
    ).astype("Int64")

    data["payment_value"] = pd.to_numeric(
        data["payment_value"],
        errors="coerce"
    ).astype("Float64")

     # 4. Data Quality Flags
    data["dq_zero_payment"] = (
        data["payment_value"].eq(0)
    )

    data["dq_invalid_payment_value"] = (
        data["payment_value"].isna() |
        (data["payment_value"] < 0)
    )

    data["dq_not_defined_payment_type"] = (
        data["payment_type"] == "not_defined"
    )

    data["dq_invalid_installments"] = (
        data["payment_installments"].isna() |
        (data["payment_installments"] < 1)
    )

    # Derived Columns
    data["is_installment_payment"] = (
        data["payment_installments"] > 1
    )

    payment_category_map = {
        "credit_card": "Credit",
        "debit_card": "Debit",
        "voucher": "Voucher",
        "boleto": "Cash Equivalent",
        "not_defined": "Unknown"
    }

    data["payment_category"] = (
        data["payment_type"]
        .map(payment_category_map)
    )

    return data