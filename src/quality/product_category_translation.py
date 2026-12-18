import pandas as pd


def validate_category_translation(df: pd.DataFrame):
    data = df.copy()

    required_columns = [
        "product_category_name",
        "product_category_name_english",
        "dq_missing_category_name",
        "dq_missing_english_name",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    hard_rules = {
        "portuguese_category_null": data["dq_missing_category_name"],
        "english_category_null": data["dq_missing_english_name"],
        "portuguese_category_duplicate": data.duplicated(
            subset=["product_category_name"],
            keep=False,
        ),
    }

    # Satu terjemahan Inggris dapat digunakan oleh beberapa
    # kategori Portugis yang berbeda.
    english_mapping_count = data.groupby("product_category_name_english")[
        "product_category_name"
    ].transform("nunique")

    soft_rules = {
        "english_translation_shared": (
            data["product_category_name_english"].notna() & english_mapping_count.gt(1)
        ),
    }

    hard_mask = pd.Series(False, index=data.index)

    for rule_mask in hard_rules.values():
        hard_mask |= rule_mask.fillna(False)

    # Membuat alasan quarantine.
    reasons = []

    for idx in data.index:
        row_reasons = [
            rule_name
            for rule_name, rule_mask in hard_rules.items()
            if bool(rule_mask.loc[idx])
        ]

        reasons.append(", ".join(row_reasons))

    data["dq_reason"] = reasons

    quarantine_df = data.loc[hard_mask].copy()

    clean_df = data.loc[~hard_mask].drop(columns=["dq_reason"]).copy()

    report = []

    for rule_name, rule_mask in hard_rules.items():
        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "hard",
                "violations": int(rule_mask.fillna(False).sum()),
            }
        )

    for rule_name, rule_mask in soft_rules.items():
        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "soft",
                "violations": int(rule_mask.fillna(False).sum()),
            }
        )

    return clean_df, quarantine_df, report
