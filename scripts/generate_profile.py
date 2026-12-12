import pandas as pd
from pathlib import Path
import os

# Path dinamis
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "outputs"


csv_files = list(RAW_DIR.glob("*.csv"))
print("Jumlah file:", len(csv_files))


# load csv
def load_csv(file_path):
    # load csv
    df = pd.read_csv(file_path, dtype=str)
    return df


# profiling mengembalikan summary dictionary
def data_profiling(df, dataset_name):
    rows, cols = df.shape

    summary = {
        "dataset_name": dataset_name,
        "rows": rows,
        "cols": cols,
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_value_total": int(df.isna().sum().sum()),
        "columns": {},
    }

    for col in df.columns:
        missing_count = int(df[col].isna().sum())
        unique_count = int(df[col].nunique())
        missing_percentage = round((df[col].isna().sum() / len(df[col])) * 100, 2)
        is_primary_key_candidate = unique_count == rows and missing_count == 0

        # Default metadata
        semantic_type = "text"
        min_date = None
        max_date = None

        # Cek datetime
        if "timestamp" in col or "_at" in col or "date" in col:
            semantic_type = "datetime"
            parsed_date = pd.to_datetime(df[col], errors="coerce")

            if parsed_date.notna().any():
                min_date = str(parsed_date.min().date())
                max_date = str(parsed_date.max().date())

        # Masukkan nilainya
        summary["columns"][col] = {
            "semantic_type": semantic_type,
            "missing_count": missing_count,
            "unique_count": unique_count,
            "missing_percentage": missing_percentage,
            "min_date": min_date,
            "max_date": max_date,
            "is_primary_key_candidate": is_primary_key_candidate,
        }

    return summary

# generate markdown
def generate_markdown_report(summary):

    md = []

    md.append(
        # f"## Tabel: {summary['dataset_name'].replace('.csv', '')}"
        f"## Tabel: {summary['dataset_name']}"
    )

    md.append(
        f"* **Total Baris:** {summary['rows']:,}"
    )

    md.append("")
    md.append("### Statistik Kolom")
    md.append("")
    md.append("| Nama Kolom | % Null | Jumlah Unik | Keterangan / Rentang Tanggal |")
    md.append("| :--- | :--- | :--- | :--- |")

    for col, info in summary["columns"].items():

        keterangan = "-"

        # datetime
        if info["semantic_type"] == "datetime":
            if info["min_date"] and info["max_date"]:
                keterangan = (
                    f"Min: {info['min_date']} | "
                    f"Max: {info['max_date']}"
                )

        # missing value
        elif info["missing_count"] > 0:
            keterangan = (
                f"Ada {info['missing_count']:,} data kosong"
            )

        # kandidat primary key
        elif info["is_primary_key_candidate"]:
            keterangan = "**Primary Key Candidate**"

        md.append(
            f"| `{col}` | "
            f"{info['missing_percentage']:.2f}% | "
            f"{info['unique_count']:,} | "
            f"{keterangan} |"
        )

    md.append("")
    md.append("### Pengecekan Duplikat Persis (Exact Duplicate)")
    md.append("")
    md.append(
        f"* **Jumlah Baris Duplikat:** "
        f"{summary['duplicate_rows']:,} baris"
    )
    
    return "\n".join(md)


all_reports = []

for file in csv_files:
    df = load_csv(file)
    summary = data_profiling(df, file.name)
    markdown_report = generate_markdown_report(summary)
    all_reports.append(markdown_report)

final_reports = "\n\n---\n\n".join(all_reports)

with open( OUTPUT_DIR / "olist_dataset_profiling.md", "w") as file:
    file.write(final_reports)  

print("File berhasil di generate")