import pandas as pd


def transform_order_reviews(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    required_columns = [
        "review_id",
        "order_id",
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    data = data[required_columns].copy()

    # String columns
    string_columns = [
        "review_id",
        "order_id",
        "review_comment_title",
        "review_comment_message",
    ]

    for col in string_columns:
        data[col] = data[col].astype("string").str.strip()

    # Numeric column
    data["review_score"] = pd.to_numeric(data["review_score"], errors="coerce").astype(
        "Int64"
    )

    # Timestamp columns
    timestamp_columns = [
        "review_creation_date",
        "review_answer_timestamp",
    ]

    for col in timestamp_columns:
        data[col] = pd.to_datetime(data[col], errors="coerce")

    # Quality flags
    data["dq_missing_review_id"] = data["review_id"].isna()
    data["dq_missing_order_id"] = data["order_id"].isna()
    data["dq_missing_review_score"] = data["review_score"].isna()

    data["dq_invalid_review_score"] = data["review_score"].notna() & ~data[
        "review_score"
    ].between(1, 5)

    data["dq_invalid_creation_date"] = data["review_creation_date"].isna()

    data["dq_invalid_answer_timestamp"] = data["review_answer_timestamp"].isna()

    data["dq_missing_comment_title"] = data["review_comment_title"].isna() | data[
        "review_comment_title"
    ].eq("")

    data["dq_missing_comment_message"] = data["review_comment_message"].isna() | data[
        "review_comment_message"
    ].eq("")

    data["dq_answer_before_creation"] = (
        data["review_answer_timestamp"] < data["review_creation_date"]
    )

    data["has_comment"] = ~data["dq_missing_comment_message"]

    return data
