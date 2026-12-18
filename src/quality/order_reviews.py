import pandas as pd


def validate_order_reviews(df: pd.DataFrame):
    data = df.copy()

    required_columns = [
        "review_id",
        "order_id",
        "review_score",
        "review_creation_date",
        "review_answer_timestamp",
        "dq_missing_review_id",
        "dq_missing_order_id",
        "dq_missing_review_score",
        "dq_invalid_review_score",
        "dq_invalid_creation_date",
        "dq_invalid_answer_timestamp",
        "dq_missing_comment_title",
        "dq_missing_comment_message",
        "dq_answer_before_creation",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    # Hard rules
    hard_rules = {
        "review_id_null": data["dq_missing_review_id"],
        "order_id_null": data["dq_missing_order_id"],
        "review_score_null": data["dq_missing_review_score"],
        "review_score_out_of_range": data["dq_invalid_review_score"],
        "review_creation_date_invalid": data["dq_invalid_creation_date"],
        "review_answer_timestamp_invalid": data["dq_invalid_answer_timestamp"],
        "review_pair_duplicate": data.duplicated(
            subset=["review_id", "order_id"], keep=False
        ),
    }

    # Soft rules
    review_id_order_count = (
        data.dropna(subset=["review_id", "order_id"])
        .groupby("review_id")["order_id"]
        .transform("nunique")
    )

    reused_review_ids = data["review_id"].notna() & review_id_order_count.reindex(
        data.index
    ).fillna(0).gt(1)

    order_review_count = data.groupby("order_id")["order_id"].transform("size")

    multiple_reviews = data["order_id"].notna() & order_review_count.gt(1)

    soft_rules = {
        "review_comment_title_missing": data["dq_missing_comment_title"],
        "review_comment_message_missing": data["dq_missing_comment_message"],
        "review_id_reused_across_orders": reused_review_ids,
        "order_has_multiple_reviews": multiple_reviews,
        "answer_before_creation": data["dq_answer_before_creation"],
    }

    # Combine hard violations
    hard_mask = pd.Series(False, index=data.index)

    for rule_mask in hard_rules.values():
        hard_mask |= rule_mask.fillna(False)

    # Build quarantine reasons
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

    # Report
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
