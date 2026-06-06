import csv
import json
import os
import time
from typing import Optional

from database import get_connection
from config import UPLOAD_DIR


def import_csv_to_table(file_path: str, table_name: str) -> tuple:
    conn = get_connection()
    cursor = conn.cursor()

    with open(file_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        if not columns:
            raise ValueError("CSV 文件没有列头")

        sanitized = [f'"{c}"' for c in columns]
        cursor.execute(f'DROP TABLE IF EXISTS "{table_name}"')
        col_defs = ", ".join([f"{c} TEXT" for c in sanitized])
        cursor.execute(f'CREATE TABLE "{table_name}" ({col_defs})')

        placeholders = ", ".join(["?" for _ in columns])
        insert_sql = f'INSERT INTO "{table_name}" ({", ".join(sanitized)}) VALUES ({placeholders})'

        rows = []
        for row in reader:
            rows.append([row.get(c, "") for c in columns])

        cursor.executemany(insert_sql, rows)
        row_count = len(rows)

    conn.commit()
    conn.close()
    return row_count, len(columns), json.dumps(columns)


def import_json_to_table(file_path: str, table_name: str) -> tuple:
    conn = get_connection()
    cursor = conn.cursor()

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or len(data) == 0:
        raise ValueError("JSON 数据格式错误：需要对象数组")

    columns = list(data[0].keys())
    sanitized = [f'"{c}"' for c in columns]

    cursor.execute(f'DROP TABLE IF EXISTS "{table_name}"')
    col_defs = ", ".join([f"{c} TEXT" for c in sanitized])
    cursor.execute(f'CREATE TABLE "{table_name}" ({col_defs})')

    placeholders = ", ".join(["?" for _ in columns])
    insert_sql = f'INSERT INTO "{table_name}" ({", ".join(sanitized)}) VALUES ({placeholders})'

    rows = []
    for item in data:
        rows.append([str(item.get(c, "")) for c in columns])

    cursor.executemany(insert_sql, rows)
    row_count = len(rows)

    conn.commit()
    conn.close()
    return row_count, len(columns), json.dumps(columns)


def get_all_datasets(user_id: Optional[int] = None) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute("SELECT * FROM datasets WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    else:
        cursor.execute("SELECT * FROM datasets ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_dataset_by_id(dataset_id: int) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM datasets WHERE id = ?", (dataset_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def create_dataset(name: str, description: str, source_type: str, file_path: str,
                   row_count: int, column_count: int, columns_info: str,
                   user_id: Optional[int] = None) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO datasets (name, description, source_type, file_path, row_count, column_count, columns_info, user_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, description, source_type, file_path, row_count, column_count, columns_info, user_id)
    )
    conn.commit()
    dataset_id = cursor.lastrowid
    conn.close()
    return {"id": dataset_id, "name": name, "description": description, "source_type": source_type,
            "file_path": file_path, "row_count": row_count, "column_count": column_count,
            "columns_info": columns_info, "user_id": user_id}


def delete_dataset(dataset_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT file_path, name FROM datasets WHERE id = ?", (dataset_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return False

    file_path = row["file_path"]
    table_name = f"dataset_{dataset_id}"

    try:
        cursor.execute(f'DROP TABLE IF EXISTS "{table_name}"')
    except Exception:
        pass

    cursor.execute("DELETE FROM saved_queries WHERE dataset_id = ?", (dataset_id,))
    cursor.execute("DELETE FROM charts WHERE dataset_id = ?", (dataset_id,))
    cursor.execute("DELETE FROM datasets WHERE id = ?", (dataset_id,))
    conn.commit()
    conn.close()

    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception:
            pass
    return True


def get_dataset_preview(dataset_id: int, limit: int = 20) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    table_name = f"dataset_{dataset_id}"

    cursor.execute(f"SELECT COUNT(*) as cnt FROM \"{table_name}\"")
    total = cursor.fetchone()["cnt"]

    cursor.execute(f"SELECT * FROM \"{table_name}\" LIMIT ?", (limit,))
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description] if cursor.description else []
    conn.close()

    return {
        "columns": columns,
        "rows": [dict(r) for r in rows],
        "total_rows": total,
        "preview_rows": len(rows)
    }