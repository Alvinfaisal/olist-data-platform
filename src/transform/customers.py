import pandas as pd


def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transform Olist customers data into Silver format.
    """

    # 1. Buat salinan agar data Bronze tidak berubah
    data = df.copy()

    # 2. Validasi kolom wajib
    required_columns = [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    # 3. Ambil kolom sesuai urutan data contract
    data = data[required_columns].copy()

    # 4. Konversi tipe data menjadi string
    data = data.astype("string")

    return data
