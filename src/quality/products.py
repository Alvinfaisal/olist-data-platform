import pandas as pd


def validate_products(df: pd.DataFrame):
    data = df.copy()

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

    # HARD RULES
    hard_rules = {
        "product_id_null": (
            data["product_id"].isna()
            | data["product_id"].astype("string").str.strip().eq("").fillna(False)
        ),
        "product_id_duplicate": data["product_id"].duplicated(keep=False),
        "invalid_dimensions": (
            data[["product_length_cm", "product_height_cm", "product_width_cm"]]
            .le(0)
            .fillna(False)
            .any(axis=1)
        ),
        "invalid_weight": (
            data["product_weight_g"].notna()
            & data["product_weight_g"].le(0).fillna(False)
        ),
        "invalid_name_length": (
            data["product_name_lenght"].notna()
            & data["product_name_lenght"].lt(0).fillna(False)
        ),
        "invalid_description_length": (
            data["product_description_lenght"].notna()
            & data["product_description_lenght"].lt(0).fillna(False)
        ),
        "invalid_photos_qty": (
            data["product_photos_qty"].notna()
            & data["product_photos_qty"].lt(0).fillna(False)
        ),
    }

    # SOFT RULES
    category = data["product_category_name"].astype("string")

    soft_rules = {
        "product_category_missing": (
            category.isna() | category.str.strip().eq("").fillna(False)
        ),
        "product_name_length_missing": (data["product_name_lenght"].isna()),
        "product_description_length_missing": (
            data["product_description_lenght"].isna()
        ),
        "product_photos_qty_missing": (data["product_photos_qty"].isna()),
        "product_weight_missing": (data["product_weight_g"].isna()),
        "product_length_missing": (data["product_length_cm"].isna()),
        "product_height_missing": (data["product_height_cm"].isna()),
        "product_width_missing": (data["product_width_cm"].isna()),
    }

    # QUARANTINE
    quarantine_mask = pd.Series(False, index=data.index)
    reasons = pd.Series("", index=data.index, dtype="string")

    report = []

    for rule_name, mask in hard_rules.items():
        mask = mask.fillna(False)

        quarantine_mask = quarantine_mask | mask

        reasons.loc[mask] = reasons.loc[mask] + rule_name + ";"

        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "hard",
                "violations": int(mask.sum()),
            }
        )

    for rule_name, mask in soft_rules.items():
        mask = mask.fillna(False)

        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "soft",
                "violations": int(mask.sum()),
            }
        )

    quarantine_df = data.loc[quarantine_mask].copy()

    quarantine_df["reason"] = reasons.loc[quarantine_mask].str.rstrip(";")

    clean_df = data.loc[~quarantine_mask].copy()

    return clean_df, quarantine_df, report
