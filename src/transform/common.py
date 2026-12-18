import os
from io import BytesIO

import boto3
import pandas as pd

import json
from pathlib import PurePosixPath


def get_minio_client():
    required_env = ["MINIO_ENDPOINT", "MINIO_ROOT_USER", "MINIO_ROOT_PASSWORD"]

    missing_env = [key for key in required_env if not os.getenv(key)]

    if missing_env:
        raise EnvironmentError(f"Missing environment variables: {missing_env}")

    return boto3.client(
        "s3",
        endpoint_url=os.getenv("MINIO_ENDPOINT"),
        aws_access_key_id=os.getenv("MINIO_ROOT_USER"),
        aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD"),
        region_name="us-east-1",
    )


def upload_silver_parquet(s3, df, table_name, bucket="silver"):
    """
    Mengubah DataFrame menjadi Parquet dan mengunggahnya
    ke MinIO Silver.

    Object key:
        table_name/table_name.parquet
    """

    if df.empty:
        raise ValueError(f"DataFrame {table_name} is empty.")

    buffer = BytesIO()

    df.to_parquet(buffer, engine="pyarrow", index=False)

    buffer.seek(0)

    object_key = f"{table_name}/{table_name}.parquet"

    s3.put_object(
        Bucket=bucket,
        Key=object_key,
        Body=buffer.getvalue(),
        ContentType="application/vnd.apache.parquet",
    )

    return {
        "table": table_name,
        "rows": len(df),
        "columns": len(df.columns),
        "object_key": object_key,
        "size_bytes": buffer.getbuffer().nbytes,
    }


def upload_quarantine_parquet(s3, df, table_name, bucket="silver"):
    """
    Mengubah DataFrame quarantine menjadi Parquet
    dan mengunggahnya ke MinIO.

    Object key:
        quarantine/table_name/table_name_quarantine.parquet
    """

    if df.empty:
        raise ValueError(f"Quarantine DataFrame {table_name} is empty.")

    if "reason" not in df.columns:
        raise ValueError("Quarantine DataFrame must contain 'reason' column.")

    buffer = BytesIO()

    df.to_parquet(buffer, engine="pyarrow", index=False)

    buffer.seek(0)

    object_key = f"quarantine/{table_name}/{table_name}_quarantine.parquet"

    s3.put_object(
        Bucket=bucket,
        Key=object_key,
        Body=buffer.getvalue(),
        ContentType="application/vnd.apache.parquet",
    )

    return {
        "table": table_name,
        "rows": len(df),
        "columns": len(df.columns),
        "object_key": object_key,
        "size_bytes": buffer.getbuffer().nbytes,
    }


def read_bronze_csv(s3, object_key, bucket="bronze", encoding="utf-8-sig"):
    response = s3.get_object(Bucket=bucket, Key=object_key)

    file_content = response["Body"].read()

    df = pd.read_csv(BytesIO(file_content), dtype=str, encoding=encoding)

    return df


def load_latest_bronze_tables(s3, bucket="bronze", metadata_prefix="metadata/"):
    response = s3.list_objects_v2(Bucket=bucket, Prefix=metadata_prefix)

    tables = {}

    for obj in response.get("Contents", []):
        manifest_key = obj["Key"]

        if not manifest_key.endswith(".json"):
            continue

        # Baca manifest
        manifest_response = s3.get_object(Bucket=bucket, Key=manifest_key)

        manifest = json.loads(manifest_response["Body"].read().decode("utf-8"))

        # Ambil informasi versi terbaru
        object_key = manifest["latest_object_key"]

        dataset_name = PurePosixPath(manifest_key).stem

        print(f"Loading {dataset_name}: " f"version {manifest['latest_version']}")

        # Baca CSV dari Bronze
        tables[dataset_name] = read_bronze_csv(
            s3=s3, object_key=object_key, bucket=bucket
        )

    return tables
