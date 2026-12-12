import os
import csv
import sqlite3

DATA_DIR = "dataset"
DB_NAME = "real_ecommerce.db"

def infer_type(values):
    is_int = True
    is_float = True
    has_data = False
    for val in values:
        val = val.strip()
        if val == "" or val.lower() in ("null", "none", "na", "nan"):
            continue
        has_data = True
        try:
            int(val)
        except ValueError:
            is_int = False
        try:
            float(val)
        except ValueError:
            is_float = False
    if not has_data:
        return "TEXT"
    if is_int:
        return "INTEGER"
    if is_float:
        return "REAL"
    return "TEXT"

def convert_value(val, col_type):
    val = val.strip()
    if val == "" or val.lower() in ("null", "none", "na", "nan"):
        return None
    if col_type == "INTEGER":
        return int(val)
    if col_type == "REAL":
        return float(val)
    return val

def import_csvs_to_sqlite():
    if not os.path.exists(DATA_DIR):
        print(f"Folder '{DATA_DIR}' not found. Please extract your Kaggle CSVs into '{DATA_DIR}/'.")
        return

    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    csv_files = [f for f in os.listdir(DATA_DIR) if f.lower().endswith(".csv")]
    if not csv_files:
        print(f"No CSV files found in '{DATA_DIR}/'.")
        return

    for file_name in sorted(csv_files):
        table_name = os.path.splitext(file_name)[0].lower().replace(" ", "_").replace("-", "_")
        file_path = os.path.join(DATA_DIR, file_name)

        with open(file_path, mode="r", encoding="utf-8-sig", errors="replace") as f:
            reader = csv.reader(f)
            headers = next(reader, None)
            if not headers:
                continue

            clean_headers = [h.strip().lower().replace(" ", "_").replace("-", "_") for h in headers]
            rows = list(reader)

            sample_rows = rows[:500]
            col_types = []
            for col_idx in range(len(clean_headers)):
                sample_vals = [r[col_idx] for r in sample_rows if col_idx < len(r)]
                col_types.append(infer_type(sample_vals))

            col_defs = ", ".join(f'"{h}" {t}' for h, t in zip(clean_headers, col_types))
            cursor.execute(f'CREATE TABLE "{table_name}" ({col_defs})')

            placeholders = ", ".join("?" for _ in clean_headers)
            insert_sql = f'INSERT INTO "{table_name}" VALUES ({placeholders})'

            batch = []
            for r in rows:
                if len(r) != len(clean_headers):
                    continue
                converted = [convert_value(r[i], col_types[i]) for i in range(len(clean_headers))]
                batch.append(converted)

            cursor.executemany(insert_sql, batch)
            print(f"Loaded {len(batch):,} rows into table '{table_name}'")

            for h in clean_headers:
                if h.endswith("_id"):
                    cursor.execute(f'CREATE INDEX IF NOT EXISTS "idx_{table_name}_{h}" ON "{table_name}" ("{h}")')

    conn.commit()
    conn.close()
    print(f"\nSuccess! Built '{DB_NAME}' from {len(csv_files)} CSV files.")

if __name__ == "__main__":
    import_csvs_to_sqlite()