
import pandas as pd
import pytest

from transform.customers import transform_customers


@pytest.fixture
def customers_df():
    """
    Data dummy untuk pengujian transformasi customers.
    Tidak mengambil data dari MinIO.
    """
    return pd.DataFrame({
        "customer_id": ["C001", "C002"],
        "customer_unique_id": ["U001", "U002"],
        "customer_zip_code_prefix": [12345, 54321],
        "customer_city": ["sao paulo", "rio de janeiro"],
        "customer_state": ["SP", "RJ"],
        "kolom_tambahan": ["A", "B"]
    })


def test_customer_schema_and_dtype(customers_df):
    result = transform_customers(customers_df)

    expected_columns = [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state"
    ]

    # Memastikan kolom dan urutannya benar
    assert list(result.columns) == expected_columns

    # Memastikan seluruh kolom menggunakan StringDtype
    assert all(
        dtype == pd.StringDtype()
        for dtype in result.dtypes
    )

    # Memastikan kolom tambahan tidak ikut terbawa
    assert "kolom_tambahan" not in result.columns


def test_transform_does_not_modify_source(customers_df):
    original = customers_df.copy(deep=True)

    transform_customers(customers_df)

    # Data input harus tetap sama
    pd.testing.assert_frame_equal(customers_df, original)


def test_missing_required_column(customers_df):
    # Hapus salah satu kolom wajib
    invalid_df = customers_df.drop(columns=["customer_state"])

    # Fungsi harus menghasilkan ValueError
    with pytest.raises(ValueError, match="Missing required columns"):
        transform_customers(invalid_df)
