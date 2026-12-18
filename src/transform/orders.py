import pandas as pd
import numpy as np
import copy


def transform_orders(df):

    data = df.copy()

    required_columns = [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    # cari kolom wajib yang tidak ditemukan didalam dataframe
    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # tampilkan hanya kolom wajib
    data = data[required_columns].copy()

    # tipe data
    string_columns = [
        "order_id",
        "customer_id",
        "order_status"
    ]

    timestamp_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for col in string_columns:
        data[col] = data[col].astype("string").str.strip()

    for col in timestamp_columns:
        data[col] = pd.to_datetime(data[col], errors="coerce")

    # Data Quality Flags
    data["dq_missing_approved"] = data["order_approved_at"].isna()
    data["dq_missing_carrier"] = data["order_delivered_carrier_date"].isna()
    data["dq_missing_customer_delivery"] = data["order_delivered_customer_date"].isna()

    data["dq_carrier_before_approved"] = (
        (data["order_delivered_carrier_date"].notna()
        & data["order_approved_at"].notna())
        & (
            data["order_delivered_carrier_date"]
            < data["order_approved_at"]
        )
    )

    data["dq_customer_before_carrier"] = (
        data["order_delivered_customer_date"].notna()
        & data["order_delivered_carrier_date"].notna()
        & (
            data["order_delivered_customer_date"]
            < data["order_delivered_carrier_date"]
        )
    )

    data["dq_delivered_without_customer_date"] = (
        data["order_status"].eq("delivered")
        & data["order_delivered_customer_date"].isna()
    )

    # Approval time: order dibuat sampai disetujui
    data["hours_to_approval"] = (
        (data["order_approved_at"] -
         data["order_purchase_timestamp"])
        .dt.total_seconds() / 3600
    )

    # Carrier preparation: approval sampai diserahkan ke kurir
    data["days_to_carrier"] = (
        (data["order_delivered_carrier_date"] -
         data["order_approved_at"])
        .dt.total_seconds() / 86400
    )

    # Delivery duration: diserahkan ke kurir sampai diterima
    data["days_to_delivered"] = (
        (data["order_delivered_customer_date"] -
         data["order_delivered_carrier_date"])
        .dt.total_seconds() / 86400
    )

    # Full order cycle: order dibuat sampai diterima
    data["order_cycle_days"] = (
        (data["order_delivered_customer_date"] -
         data["order_purchase_timestamp"])
        .dt.total_seconds() / 86400
    )

    # Selisih aktual dengan estimasi berdasarkan tanggal kalender
    data["delivery_delay"] = (
        data["order_delivered_customer_date"] -
        data["order_estimated_delivery_date"]
    )

    data["delivery_delay_days"] = (
        data["order_delivered_customer_date"].dt.normalize() - data["order_estimated_delivery_date"].dt.normalize()
    ).dt.days

    # Flag keterlambatan
    data["is_late_delivery"] = (
        data["delivery_delay_days"] > 0
    ).astype("boolean")

    # Klasifikasi performa pengiriman
    data["delivery_performance"] = np.select(
        [
            data["delivery_delay_days"] < 0,
            data["delivery_delay_days"] == 0,
            data["delivery_delay_days"] > 0
        ],
        [
            "early",
            "on_time",
            "late"
        ],
        default="unknown"
    )
    
    return data