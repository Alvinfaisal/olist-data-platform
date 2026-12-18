
import pandas as pd


def validate_order_items(df: pd.DataFrame):
    data = df.copy()

    required_columns = [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "price",
        "freight_value",
        "shipping_limit_date",
        "dq_invalid_price",
        "dq_invalid_freight",
        "dq_missing_shipping_limit",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    # Hard rules
    hard_rules = {
        "order_id_null": data["order_id"].isna() | data["order_id"].eq(""),
        "order_item_id_null": data["order_item_id"].isna(),
        "order_item_id_duplicate": data.duplicated(
            subset=["order_id", "order_item_id"], keep=False
        ),
        "product_id_null": data["product_id"].isna() | data["product_id"].eq(""),
        "seller_id_null": data["seller_id"].isna() | data["seller_id"].eq(""),
        "invalid_price": data["dq_invalid_price"],
        "invalid_freight": data["dq_invalid_freight"],
    }

    # Soft rules
    soft_rules = {
        "missing_shipping_limit_date": data["dq_missing_shipping_limit"],
    }

    # Gabungkan seluruh hard violations per baris
    hard_violation = pd.Series(False, index=data.index)
    reasons = pd.Series("", index=data.index, dtype="string")

    for rule_name, mask in hard_rules.items():
        mask = mask.fillna(False).astype(bool)

        hard_violation |= mask
        reasons.loc[mask] += rule_name + ";"

    # Gabungkan soft violations untuk laporan
    report = []

    for rule_name, mask in hard_rules.items():
        report.append({
            "rule_name": rule_name,
            "rule_type": "hard",
            "violations": int(mask.fillna(False).sum()),
        })

    for rule_name, mask in soft_rules.items():
        report.append({
            "rule_name": rule_name,
            "rule_type": "soft",
            "violations": int(mask.fillna(False).sum()),
        })

    # Pisahkan clean dan quarantine
    clean_df = data.loc[~hard_violation].copy()
    quarantine_df = data.loc[hard_violation].copy()

    quarantine_df["reason"] = reasons.loc[hard_violation].str.rstrip(";")

    return clean_df, quarantine_df, report
