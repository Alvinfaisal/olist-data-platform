
import pandas as pd


def validate_orders(df: pd.DataFrame):

    data = df.copy()

    required_columns = [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # HARD RULES
    valid_statuses = {
        "created",
        "approved",
        "invoiced",
        "processing",
        "shipped",
        "delivered",
        "unavailable",
        "canceled",
    }

    hard_rules = {
        "order_id_null": (
            data["order_id"].isna()
            | data["order_id"].astype("string").str.strip().eq("").fillna(False)
        ),

        "order_id_duplicate": data["order_id"].duplicated(keep=False),

        "customer_id_null": (
            data["customer_id"].isna()
            | data["customer_id"].astype("string").str.strip().eq("").fillna(False)
        ),

        "purchase_timestamp_missing": (
            data["order_purchase_timestamp"].isna()
        ),

        "invalid_order_status": (
            data["order_status"].isna()
            | ~data["order_status"].isin(valid_statuses)
        ),
    }

    # SOFT RULES
    soft_rules = {
        "missing_approved_timestamp": (
            data["order_approved_at"].isna()
        ),

        "missing_carrier_timestamp": (
            data["order_delivered_carrier_date"].isna()
        ),

        "missing_customer_delivery_timestamp": (
            data["order_delivered_customer_date"].isna()
        ),

        "missing_estimated_delivery_timestamp": (
            data["order_estimated_delivery_date"].isna()
        ),

        "carrier_before_approved": (
            data["dq_carrier_before_approved"]
        ),

        "customer_before_carrier": (
            data["dq_customer_before_carrier"]
        ),

        "delivered_without_customer_date": (
            data["dq_delivered_without_customer_date"]
        ),

        "approved_before_purchase": (
            data["order_approved_at"].notna()
            & data["order_purchase_timestamp"].notna()
            & (
                data["order_approved_at"]
                < data["order_purchase_timestamp"]
            )
        ),
    }

    # QUARANTINE
    quarantine_mask = pd.Series(False, index=data.index)
    reasons = pd.Series("", index=data.index, dtype="string")
    report = []

    for rule_name, mask in hard_rules.items():
        mask = mask.fillna(False)

        quarantine_mask = quarantine_mask | mask

        reasons.loc[mask] = (
            reasons.loc[mask] + rule_name + ";"
        )

        report.append({
            "rule_name": rule_name,
            "rule_type": "hard",
            "violations": int(mask.sum()),
        })

    for rule_name, mask in soft_rules.items():
        mask = mask.fillna(False)

        report.append({
            "rule_name": rule_name,
            "rule_type": "soft",
            "violations": int(mask.sum()),
        })

    quarantine_df = data.loc[quarantine_mask].copy()
    quarantine_df["reason"] = (
        reasons.loc[quarantine_mask].str.rstrip(";")
    )

    clean_df = data.loc[~quarantine_mask].copy()

    return clean_df, quarantine_df, report
