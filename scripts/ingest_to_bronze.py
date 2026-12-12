import hashlib, os, csv, json, boto3, time
from pathlib import Path
from botocore.exceptions import ClientError
from datetime import datetime, timezone, timedelta

# setting path
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"
BUCKET_NAME = "bronze"

s3_client = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ROOT_USER"),
    aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD"),
)


def find_csv_files(data_dir: Path) -> list[Path]:
    csv_files = []
    for csv in data_dir.glob("*.csv"):
        csv_files.append(csv)

    return csv_files


def calculate_checksum(file_path: Path) -> str:
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        chunk = file.read(1024 * 1024)

        while chunk:
            sha256.update(chunk)
            chunk = file.read(1024 * 1024)

    return sha256.hexdigest()


def count_rows(file_path: Path) -> int:
    with open(file_path, "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader, None)
        row_count = sum(1 for row in reader)
    return row_count


def get_ingest_timestamp() -> str:
    WIB = timezone(timedelta(hours=7))
    return datetime.now(WIB).isoformat()


def get_manifest_key(table_name: str) -> str:
    object_key = f"metadata/{table_name}.json"
    return object_key


def get_data_object_key(table_name: str, version: int) -> str:
    object_key = f"data/{table_name}/version_{version:03d}.csv"
    return object_key


def upload_to_minio(s3, bucket_name: str, file_path: Path, object_key: str) -> None:

    s3.upload_file(Bucket=bucket_name, Filename=str(file_path), Key=object_key)

    print(f"Berhasil upload: {object_key}")


def save_manifest_to_minio(
    s3, bucket_name: str, object_key: str, manifest: dict
) -> None:

    manifest_bytes = json.dumps(manifest, indent=4, ensure_ascii=False).encode("utf-8")

    s3.put_object(
        Bucket=bucket_name,
        Key=object_key,
        Body=manifest_bytes,
        ContentType="application/json",
    )

    print(f"Manifest berhasil disimpan: {object_key}")


def load_manifest_from_minio(s3, bucket_name: str, object_key: str) -> dict | None:
    try:
        response = s3.get_object(Bucket=bucket_name, Key=object_key)

        manifest_bytes = response["Body"].read()
        manifest_string = manifest_bytes.decode("utf-8")

        manifest = json.loads(manifest_string)

        return manifest

    except ClientError as e:
        error_code = e.response["Error"]["Code"]

        if error_code in ["NoSuchKey", "404", "NotFound"]:
            print(f"Manifest tidak ditemukan {object_key}")
            return None
        else:
            raise


def process_file(s3, bucket_name: str, file_path: Path) -> dict:
    table_name = file_path.stem

    # 1. Ambil manifest
    manifest_key = get_manifest_key(table_name)
    manifest = load_manifest_from_minio(s3, bucket_name, manifest_key)

    # 2. Hitung checksum lokal
    checksum = calculate_checksum(file_path)

    # 3. Tentukan versi dan status
    if manifest is None:
        version = 1
        status = "uploaded"

    else:
        latest_version = manifest["latest_version"]
        latest_record = manifest["versions"][-1]

        if checksum == latest_record["checksum"]:
            return {
                "source_name": file_path.name,
                "status": "unchanged",
                "row_count": latest_record["row_count"],
                "file_size": latest_record["file_size"],
                "ingest_timestamp": latest_record["ingest_timestamp"],
            }

        version = latest_version + 1
        status = "new_version"

    # 4. Hitung metadata
    file_size = file_path.stat().st_size
    row_count = count_rows(file_path)

    # 5. Tentukan object key CSV
    data_key = get_data_object_key(table_name, version)

    # 6. Upload CSV
    upload_to_minio(s3, bucket_name, file_path, data_key)

    # 7. Buat timestamp setelah upload berhasil
    ingest_timestamp = get_ingest_timestamp()

    # 8. Buat catatan versi
    version_record = {
        "version": version,
        "checksum": checksum,
        "file_size": file_size,
        "row_count": row_count,
        "object_key": data_key,
        "ingest_timestamp": ingest_timestamp,
    }

    # 9. Buat atau perbarui manifest
    if manifest is None:
        manifest = {
            "source_name": file_path.name,
            "latest_version": version,
            "latest_object_key": data_key,
            "versions": [version_record],
        }
    else:
        manifest["latest_version"] = version
        manifest["latest_object_key"] = data_key
        manifest["versions"].append(version_record)

    # 10. Simpan manifest
    save_manifest_to_minio(s3, bucket_name, manifest_key, manifest)

    # 11. Kembalikan hasil pemrosesan
    return {
        "source_name": file_path.name,
        "status": status,
        "row_count": row_count,
        "file_size": file_size,
        "ingest_timestamp": ingest_timestamp,
    }


def generate_bronze_report(results: list[dict]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = OUTPUT_DIR / "bronze_report.md"

    lines = [
        "# Bronze Ingestion Report",
        "",
        "| Source | Status | Rows | File Size (bytes) | Ingest Timestamp |",
        "|---|---|---:|---:|---|",
    ]

    for result in results:
        lines.append(
            f"| {result['source_name']} "
            f"| {result['status']} "
            f"| {result['row_count']} "
            f"| {result['file_size']} "
            f"| {result['ingest_timestamp']} |"
        )

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Bronze report berhasil dibuat: {report_path}")


import time


def run_ingestion():
    start_time = time.perf_counter()

    csv_files = find_csv_files(DATA_DIR)
    results = []

    for file_path in csv_files:
        result = process_file(
            s3=s3_client, bucket_name=BUCKET_NAME, file_path=file_path
        )

        results.append(result)

        print(
            f"{result['source_name']} | "
            f"{result['status']} | "
            f"{result['row_count']} rows"
        )

    report_path = OUTPUT_DIR / "bronze_report.md"

    if not report_path.exists() or any(
        result["status"] != "unchanged" for result in results
    ):
        generate_bronze_report(results)
    else:
        print("Tidak ada perubahan data. Bronze report tidak diperbarui.")

    duration = time.perf_counter() - start_time

    print(f"\nTotal files: {len(results)}")
    print(f"Total ingestion time: {duration:.2f} seconds")

    return results


def main():
    run_ingestion()


if __name__ == "__main__":
    main()
