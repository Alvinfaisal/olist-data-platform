import pandas as pd


def validate_customers(df: pd.DataFrame):
    """
    Validasi customers data

    Returns:
        clean_df: baris yang lolos hard rules
        quarantine_df: baris yang melanggar hard rules
        report: jumlah pelanggaran per rules

    """

    data = df.copy()

    hard_rules = {
        "customer_id_null": data["customer_id"].isna()
        | data["customer_id"].str.strip().eq(""),
        "customer_id_duplicate": data["customer_id"].duplicated(keep=False),
        "customer_unique_id_null": data["customer_unique_id"].isna()
        | data["customer_unique_id"].str.strip().eq(""),
        "invalid_zip_code": ~data["customer_zip_code_prefix"]
        .str.strip()
        .str.fullmatch(r"\d{5}", na=False),
    }

    soft_rules = {
        "customer_city_empty": data["customer_city"].isna()
        | data["customer_city"].str.strip().eq(""),
        "customer_state_empty": data["customer_state"].isna()
        | data["customer_state"].str.strip().eq(""),
    }

    quarantine_mask = pd.Series(False, index=data.index)
    reasons = pd.Series("", index=data.index, dtype="string")

    report = []

    for rule_name, mask in hard_rules.items():
        quarantine_mask = quarantine_mask | mask

        reasons.loc[mask] = reasons.loc[mask] + rule_name + ";"

        report.append(
            {"rule_name": rule_name, "rule_type": "hard", "violations": int(mask.sum())}
        )

    for rule_name, mask in soft_rules.items():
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
