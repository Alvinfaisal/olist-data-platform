import pandas as pd


def validate_sellers(df: pd.DataFrame):
    """
    Validasi sellers data.

    Returns:
        clean_df: baris yang lolos hard rules
        quarantine_df: baris yang melanggar hard rules
        report: jumlah pelanggaran per rules
    """

    data = df.copy()

    hard_rules = {
        "seller_id_null": (
            data["seller_id"].isna() | data["seller_id"].str.strip().eq("")
        ),
        "seller_id_duplicate": data["seller_id"].duplicated(keep=False),
        "invalid_zip_code": ~data["seller_zip_code_prefix"]
        .str.strip()
        .str.fullmatch(
            r"\d{5}",
            na=False,
        ),
    }

    soft_rules = {
        "seller_city_empty": (
            data["seller_city"].isna() | data["seller_city"].str.strip().eq("")
        ),
        "seller_state_empty": (
            data["seller_state"].isna() | data["seller_state"].str.strip().eq("")
        ),
    }

    quarantine_mask = pd.Series(False, index=data.index)
    reasons = pd.Series("", index=data.index, dtype="string")

    report = []

    # Evaluasi hard rules
    for rule_name, mask in hard_rules.items():

        quarantine_mask = quarantine_mask | mask
        reasons.loc[mask] = reasons.loc[mask] + rule_name + ";"

        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "hard",
                "violations": int(mask.sum()),
            }
        )

    # Evaluasi soft rules
    for rule_name, mask in soft_rules.items():

        report.append(
            {
                "rule_name": rule_name,
                "rule_type": "soft",
                "violations": int(mask.sum()),
            }
        )

    # Pisahkan clean dan quarantine
    quarantine_df = data.loc[quarantine_mask].copy()

    quarantine_df["reason"] = reasons.loc[quarantine_mask].str.rstrip(";")

    clean_df = data.loc[~quarantine_mask].copy()

    return clean_df, quarantine_df, report
