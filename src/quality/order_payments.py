import pandas as pd


def validate_order_payments(df: pd.DataFrame):
    data = df.copy()

    required_columns = [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value",
        "dq_zero_payment",
        "dq_invalid_payment_value",
        "dq_not_defined_payment_type",
        "dq_invalid_installments",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    # Hard rules
    hard_rules = {
        "order_id_null": (data["order_id"].isna() | data["order_id"].eq("")),
        "payment_sequential_null": (data["payment_sequential"].isna()),
        "payment_sequential_duplicate": data.duplicated(
            subset=["order_id", "payment_sequential"], keep=False
        ),
        "invalid_payment_value": data["dq_invalid_payment_value"],
        "invalid_installments": data["dq_invalid_installments"],
    }

    # Soft rules
    soft_rules = {
        "zero_payment": data["dq_zero_payment"],
        "not_defined_payment_type": data["dq_not_defined_payment_type"],
    }

    hard_violation = pd.Series(False, index=data.index)
    reasons = pd.Series("", index=data.index, dtype="string")

    for rule_name, mask in hard_rules.items():
        mask = mask.fillna(False).astype(bool)
        hard_violation |= mask
        reasons.loc[mask] += rule_name + ";"

    report = []

    for rule_name, mask in hard_rules.items():
        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "hard",
                "violations": int(mask.fillna(False).sum()),
            }
        )

    for rule_name, mask in soft_rules.items():
        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "soft",
                "violations": int(mask.fillna(False).sum()),
            }
        )

    clean_df = data.loc[~hard_violation].copy()
    quarantine_df = data.loc[hard_violation].copy()

    quarantine_df["reason"] = reasons.loc[hard_violation].str.rstrip(";")

    return clean_df, quarantine_df, report
