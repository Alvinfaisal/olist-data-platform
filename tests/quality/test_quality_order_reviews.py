import pandas as pd
import pytest

from src.transform.order_reviews import transform_order_reviews
from src.quality.order_reviews import validate_order_reviews


def sample_reviews():
    return pd.DataFrame(
        {
            "review_id": ["r1", "r2"],
            "order_id": ["o1", "o2"],
            "review_score": ["5", "4"],
            "review_comment_title": ["Good", "Nice"],
            "review_comment_message": ["Great product", "Fast delivery"],
            "review_creation_date": [
                "2018-01-01 10:00:00",
                "2018-01-02 10:00:00",
            ],
            "review_answer_timestamp": [
                "2018-01-01 11:00:00",
                "2018-01-02 11:00:00",
            ],
        }
    )


def prepare_data(df):
    transformed = transform_order_reviews(df)
    return validate_order_reviews(transformed)


def get_rule(report, rule_name):
    return next(rule for rule in report if rule["rule"] == rule_name)


def test_transform_review_data():
    df = transform_order_reviews(sample_reviews())

    assert len(df) == 2
    assert str(df["review_score"].dtype) == "Int64"
    assert pd.api.types.is_datetime64_any_dtype(df["review_creation_date"])
    assert df["has_comment"].all()


def test_valid_reviews_pass():
    clean, quarantine, report = prepare_data(sample_reviews())

    assert len(clean) == 2
    assert len(quarantine) == 0
    assert get_rule(report, "review_id_null")["violations"] == 0


@pytest.mark.parametrize(
    "column,value,expected_rule",
    [
        ("review_id", None, "review_id_null"),
        ("order_id", None, "order_id_null"),
        ("review_score", None, "review_score_null"),
        ("review_score", "6", "review_score_out_of_range"),
        (
            "review_creation_date",
            "invalid-date",
            "review_creation_date_invalid",
        ),
        (
            "review_answer_timestamp",
            "invalid-date",
            "review_answer_timestamp_invalid",
        ),
    ],
)
def test_hard_rule_violations(column, value, expected_rule):
    df = sample_reviews()
    df.loc[0, column] = value

    clean, quarantine, report = prepare_data(df)

    assert len(quarantine) == 1
    assert len(clean) == 1
    assert get_rule(report, expected_rule)["violations"] == 1


def test_duplicate_review_order_pair_is_quarantined():
    df = sample_reviews()
    df.loc[1, "review_id"] = "r1"
    df.loc[1, "order_id"] = "o1"

    clean, quarantine, report = prepare_data(df)

    assert len(quarantine) == 2
    assert len(clean) == 0
    assert get_rule(report, "review_pair_duplicate")["violations"] == 2


def test_soft_rules_do_not_quarantine():
    df = sample_reviews()

    # Komentar kosong pada review pertama
    df.loc[0, "review_comment_title"] = None
    df.loc[0, "review_comment_message"] = None

    # review_id sama, tetapi order berbeda
    # r1 pada o1 dan o2
    df.loc[1, "review_id"] = "r1"

    # Tambahkan review ketiga:
    # order o1 memiliki dua review berbeda (r1 dan r3)
    third_review = df.iloc[[1]].copy()
    third_review["review_id"] = "r3"
    third_review["order_id"] = "o1"

    df = pd.concat([df, third_review], ignore_index=True)

    # Jawaban sebelum tanggal review dibuat
    df.loc[1, "review_answer_timestamp"] = "2017-12-31 10:00:00"

    clean, quarantine, report = prepare_data(df)

    assert len(clean) == 3
    assert len(quarantine) == 0

    violations = {item["rule"]: item["violations"] for item in report}

    assert violations["review_comment_title_missing"] == 1
    assert violations["review_comment_message_missing"] == 1
    assert violations["review_id_reused_across_orders"] == 2
    assert violations["order_has_multiple_reviews"] == 2
    assert violations["answer_before_creation"] == 1


def test_quality_gate_does_not_modify_source():
    df = transform_order_reviews(sample_reviews())
    original = df.copy(deep=True)

    validate_order_reviews(df)

    pd.testing.assert_frame_equal(df, original)


def test_missing_required_column_raises_error():
    df = sample_reviews().drop(columns=["review_score"])

    with pytest.raises(ValueError, match="Missing required columns"):
        transform_order_reviews(df)
