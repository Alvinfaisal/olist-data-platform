import hashlib, os, csv, json
import boto3
from pathlib import Path
from botocore.exceptions import ClientError
from datetime import datetime, timezone

# setting path
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "raw"
BUCKET_NAME = "bronze"

s3_client = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ROOT_USER"),
    aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD"),
)


def checksum_file(file_path: Path, chunk_size: int = 8192) -> str:
    """
    Menghitung checksum SHA256 dari sebuah file

    Args:
        file_path: Path ke file yang akan diperiksa
        chunk_size: Ukuran file yang dibaca bertahap default 8192 bytes

    Returns:
        checksum SHA256 dalam format hexadecimal
    """
    # buat obejct untuk hash
    sha256 = hashlib.sha256()

    # chunk atau streaming
    with open(file_path, "rb") as f:
        chunk = f.read(chunk_size)

        while chunk:
            sha256.update(chunk)
            chunk = f.read(chunk_size)

        checksum = sha256.hexdigest()
    return checksum


def get_file_size(file_path: Path) -> int:
    """
    Menghitung ukuran file dalam bytes

    Args:
        file_path: Path file yang akan diperiksa

    Returns:
        ukuran file
    """
    size = file_path.stat().st_size
    return size


def get_row_count(file_path: Path) -> int:
    """
    Menghitung jumlah baris data dalam file csv
    header tidak dihitung sebagai baris data

    Args:
        file_path: Path file yang akan diperiksa

    Return:
        jumlah baris atau record
    """
    with open(file_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        row_count = sum(1 for row in reader)

    return row_count


def get_metadata(file_path: Path) -> dict:
    """
    Membuat metadata dengan menggabungkan hasil dari fungsi checksum, file size dan row count

    Args:
        file_path: Path lokasi file csv

    Returns:
        dictionary berisikan metadata atau info tentang sebuah file csv
    """
    # pastikan path yang dimasukkan sudah menjadi object PATH
    file_path = Path(file_path)

    file_name = file_path.name
    file_size = get_file_size(file_path)
    checksum = checksum_file(file_path)
    row_count = get_row_count(file_path)

    metadata = {
        "file_name": file_name,
        "file_size": file_size,
        "checksum": checksum,
        "row_count": row_count,
    }

    return metadata


def get_all_metadata(DATA_DIR: Path) -> list[dict]:
    """
    mengumpulkan semua metadata dari setiap file csv

    Args:
        DATA_DIR: Path folder yang berisikan seluruh file csv

    Returns:
        Sebuah list of dictionaries dari masing masing file csv atau table
    """
    # variabel untung menampung hasil
    all_metadata = []

    # cari semua file berakhiran .csv
    csv_files = list(DATA_DIR.glob("*.csv"))

    # lakukan perulangan untuk mengakses file pathnya
    for file in csv_files:
        # aplikasikan fungsi metadata ke setiap file path
        metadata = get_metadata(file)

        # tambahkan ke lists
        all_metadata.append(metadata)

    return all_metadata


def build_manifest(all_metadata: list[dict]) -> dict[str, dict]:
    """
    Membuat struktur manifest dari metadata setiap file

    Nama file digunakan sebagai key, dan metadata file disimpan sebagai value

    Args:
        all_metadata: List metadata file yang berisi file_name, file_size, checksum dan row_count

    Returns:
        Dictionary manifest
    """
    manifest = {}

    for metadata in all_metadata:
        manifest[metadata["file_name"]] = {
            "file_size": metadata["file_size"],
            "checksum": metadata["checksum"],
            "row_count": metadata["row_count"],
        }
    return manifest


def check_file_status(previous_manifest, current_metadata):
    if not previous_manifest:
        return "new"
    elif previous_manifest["checksum"] == current_metadata["checksum"]:
        return "unchanged"
    else:
        return "modified"


def compare_manifest(
    previous_manifest: dict[str, dict], current_metadata: list[dict]
) -> dict:
    """
    Membandingkan hasil checksum dari current metadata dengan previous manifest

    Args:
        previous_manifest: hasil dari load manifest sebelumnya
        current_metadata: perihtungan metadata terbaru dari file saat ini

    Returns:
        Dictionary berisikan laporan yang menunjukkan status dari setiap file (new, unchanged, modified)

    """
    #  simpan hasil report
    status_report = {}

    for current in current_metadata:
        file_name = current["file_name"]

        previous = previous_manifest.get(file_name)

        # tentukan status -> pakai fungsi check_file_status yang sudah dibuat
        status = check_file_status(previous, current)

        status_report[file_name] = status

    return status_report


def get_files_to_upload(status_report: dict) -> list:
    """
    Menentukan file mana yang boleh diupload berdasarkan hasil status report

    Args:
        status_report: dictionary berisikan pasangan file_name dan status

    Returns:
        list berisikan nama file yang akan diupload
    """
    files_to_upload = []

    for file_name, status in status_report.items():
        # jika status nya bukan "unchanged" maka boleh upload
        if status != "unchanged":
            files_to_upload.append(file_name)

    return files_to_upload


def get_upload_paths(files_to_upload: list, DATA_DIR: Path) -> list:
    """
    Mendapatkan path lokasi file yang akan diupload

    Args:
        file_to_upload: list daftar file yang akan diupload
        DATA_DIR: lokasi folder yang berisikan semua file raw csv

    Returns:
         list daftar lokasi Path file csv yang akan diupload
    """
    upload_paths = []

    for file_name in files_to_upload:
        # lokasi setiap file
        file_path = DATA_DIR / file_name

        upload_paths.append(file_path)

    return upload_paths


def prepare_upload_files(upload_paths: list) -> list[dict]:
    """
    Membuat dictionary dengan struktur yang sesuai dengan yang diminta saat akan upload ke MinIO

    yaitu file_path dan object_name

    Args:
        upload_paths: kumpulan lokasi file Path dari file yang akan di upload

    Returns:
        list dictionary yang berisi file_path dan object_name

    """
    upload_files = []

    for file_path in upload_paths:
        file_name = file_path.name

        upload_files.append(
            {"file_path": file_path, "object_name": f"data/{file_name}"}
        )

    return upload_files


def upload_to_minio(s3, bucket_name: str, file_path: Path, object_name: str) -> None:
    """
    Melakukan upload ke MinIo

    Args:
        s3: s3 client
        bucket_name: nama bucket tujuan
        file_path: lokasi Path file yang akan di upload
        object_name: key object dipakai didalam minio

    Returns:
        None
    """
    s3.upload_file(Filename=str(file_path), Bucket=bucket_name, Key=object_name)

    print(f"Berhasil upload {object_name}")


def upload_new_or_modified_files(s3, bucket_name, status_report, DATA_DIR):
    # 1. file mana yang akan di upload
    file_to_upload = get_files_to_upload(status_report)

    # 2. Dapatkan path lengkapnya dari setiap file untuk upload
    upload_paths = get_upload_paths(file_to_upload, DATA_DIR)

    # 3. Buat dictionary untuk menampung 2 informasi penting yaitu file_path dan object_name
    upload_files = prepare_upload_files(upload_paths)

    # 4. setelah semua informasi sudah lengkap tinggal upload ke minio
    for file in upload_files:
        upload_to_minio(s3, bucket_name, file["file_path"], file["object_name"])

    return upload_files


def upload_manifest(s3, bucket_name: str, manifest: dict) -> None:
    """
    Melakukan upload manifest ke dalam minio

    Args:
        s3: s3 client
        bucket_name: nama bucket tujuan
        manifest:

    Returns:
        None
    """
    # 1. ubah jadi json string -> manifest yang dimasukkan masih berupa python dictionary
    manifest_json = json.dumps(manifest, indent=4)

    # 2. upload
    s3.put_object(
        Bucket=bucket_name,
        Key="metadata/manifest.json",
        Body=manifest_json,
        ContentType="application/json",
    )

    print("Manifest berhasil di upload")


def load_manifest_from_minio(s3, bucket_name: str) -> dict:
    """
    Membaca file manifest json dari dalam MinIo
    Jika manifest belum tersedia, mengembalikan dictionary kosong.

    file manifest yang didalam mino berformat json dan harus dilakukan decode agar kembali ke dictionary python

    Args:
        s3: s3 client
        bucket_name: nama bucket

    Returns:
        dictionary manifest
    """
    try:
        # 1. Ambil manifest dari MinIO
        response = s3.get_object(Bucket=bucket_name, Key="metadata/manifest.json")

        # display(response["Body"].read().decode("utf-8"))
        # 2. Baca Body
        manifest_bytes = response["Body"].read()

        # 3. Decode bytes menjadi string
        manifest_string = manifest_bytes.decode("utf-8")

        # 4. Ubah JSON menjadi dictionary
        manifest = json.loads(manifest_string)

        # 5. Return dictionary
        return manifest

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        # tangkap error key tidak ditemukan
        if error_code in ["NoSuchKey", "404", "NotFound"]:
            print("Manifest belum tersedia. First ingestion")
            return {}

        # jika ditemukan error lain tetap akan dilempar error dan tidak di abaikan
        raise


def run_ingestion(s3, bucket_name: str, data_dir: Path) -> None:
    """
    Melakukan upload file raw csv ke dalam Minio layer bronze

    Args:
        s3: s3 client MinIo
        bucket_name: nama bucket
        data_dir: Lokasi Path folder file csv
    """

    # 1. Ambil metadata terbaru dari seluruh CSV
    current_metadata = get_all_metadata(data_dir)

    # 2. Ambil manifest sebelumnya dari MinIO
    previous_manifest = load_manifest_from_minio(s3, bucket_name)

    # 3. Bandingkan manifest sebelumnya dengan metadata terbaru
    status_report = compare_manifest(previous_manifest, current_metadata)

    # 4. Upload file baru atau yang berubah
    uploaded_files = upload_new_or_modified_files(
        s3, bucket_name, status_report, data_dir
    )

    # 5. Buat manifest terbaru
    current_manifest = build_manifest(current_metadata)

    # 6. Upload manifest terbaru ke MinIO
    upload_manifest(s3, bucket_name, current_manifest)

    # 7. Tampilkan ringkasan proses
    total_files = len(current_metadata)
    total_uploaded = len(uploaded_files)
    total_unchanged = sum(
        1 for status in status_report.values() if status == "unchanged"
    )

    print("\n===== INGESTION SUMMARY =====")
    print(f"Total file       : {total_files}")
    print(f"Berhasil upload  : {total_uploaded}")
    print(f"Tidak berubah    : {total_unchanged}")
    print("Ingestion selesai.")


def main():
    run_ingestion(s3_client, BUCKET_NAME, DATA_DIR)


if __name__ == "__main__":
    main()
