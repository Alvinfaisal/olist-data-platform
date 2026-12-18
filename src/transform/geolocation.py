import pandas as pd


def transform_geolocation(df: pd.DataFrame) -> pd.DataFrame:
    data = df.copy()

    required_columns = [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state",
    ]

    missing_columns = [col for col in required_columns if col not in data.columns]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    data = data[required_columns].copy()

    # ZIP prefix harus tetap berupa string agar leading zero tidak hilang.
    data["geolocation_zip_code_prefix"] = (
        data["geolocation_zip_code_prefix"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    # Koordinat dikonversi menjadi numerik.
    data["geolocation_lat"] = pd.to_numeric(
        data["geolocation_lat"],
        errors="coerce",
    ).astype("Float64")

    data["geolocation_lng"] = pd.to_numeric(
        data["geolocation_lng"],
        errors="coerce",
    ).astype("Float64")

    # Normalisasi teks lokasi.
    for col in ["geolocation_city", "geolocation_state"]:
        data[col] = data[col].astype("string").str.strip().replace("", pd.NA)

    # Hard rule flags.
    data["dq_missing_zip_prefix"] = data["geolocation_zip_code_prefix"].isna()

    data["dq_invalid_zip_prefix"] = data["geolocation_zip_code_prefix"].notna() & ~data[
        "geolocation_zip_code_prefix"
    ].str.fullmatch(r"\d{5}", na=False)

    data["dq_invalid_latitude"] = data["geolocation_lat"].isna() | ~data[
        "geolocation_lat"
    ].between(-90, 90)

    data["dq_invalid_longitude"] = data["geolocation_lng"].isna() | ~data[
        "geolocation_lng"
    ].between(-180, 180)

    # Soft rule: perkiraan bounding box wilayah Brasil.
    valid_coordinates = ~data["dq_invalid_latitude"] & ~data["dq_invalid_longitude"]

    inside_brazil = data["geolocation_lat"].between(-34, 6) & data[
        "geolocation_lng"
    ].between(-74, -34)

    data["dq_outside_brazil"] = valid_coordinates & ~inside_brazil

    data["dq_missing_city"] = data["geolocation_city"].isna()
    data["dq_missing_state"] = data["geolocation_state"].isna()

    return data
