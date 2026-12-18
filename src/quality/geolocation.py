import numpy as np
import pandas as pd


def validate_geolocation(df: pd.DataFrame):
    data = df.copy()

    required_columns = [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state",
        "dq_missing_zip_prefix",
        "dq_invalid_zip_prefix",
        "dq_invalid_latitude",
        "dq_invalid_longitude",
        "dq_outside_brazil",
        "dq_missing_city",
        "dq_missing_state",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    hard_rules = {
        "zip_prefix_null": data["dq_missing_zip_prefix"],
        "zip_prefix_invalid": data["dq_invalid_zip_prefix"],
        "latitude_invalid": data["dq_invalid_latitude"],
        "longitude_invalid": data["dq_invalid_longitude"],
    }

    # Duplikasi seluruh atribut lokasi, bukan ZIP prefix saja.
    soft_rules = {
        "coordinates_outside_brazil": data["dq_outside_brazil"],
        "city_missing": data["dq_missing_city"],
        "state_missing": data["dq_missing_state"],
        "exact_duplicate_record": data.duplicated(
            subset=[
                "geolocation_zip_code_prefix",
                "geolocation_lat",
                "geolocation_lng",
                "geolocation_city",
                "geolocation_state",
            ],
            keep=False,
        ),
    }

    hard_mask = pd.Series(False, index=data.index)

    for rule_mask in hard_rules.values():
        hard_mask |= rule_mask.fillna(False)

    # Membuat alasan quarantine secara vektor.
    reasons = np.full(len(data), "", dtype=object)

    for rule_name, rule_mask in hard_rules.items():
        mask = rule_mask.fillna(False).to_numpy(dtype=bool)

        reasons = np.where(
            mask,
            np.where(
                reasons == "",
                rule_name,
                reasons + ", " + rule_name,
            ),
            reasons,
        )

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
