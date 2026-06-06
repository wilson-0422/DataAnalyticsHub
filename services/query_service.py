import time
from typing import Optional

from database import get_connection


def execute_sql(sql_text: str, params: Optional[dict] = None, user_id: Optional[int] = None,
                dataset_id: Optional[int] = None) -> dict:
    conn = get_connection()
    cursor = conn.cursor()

    start = time.time()

    try:
        if params:
            cursor.execute(sql_text, params)
        else:
            cursor.execute(sql_text)

        if sql_text.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            result = {"columns": columns, "rows": [dict(r) for r in rows], "row_count": len(rows)}
        else:
            conn.commit()
            result = {"columns": [], "rows": [], "row_count": 0, "affected_rows": cursor.rowcount}

        elapsed = (time.time() - start) * 1000
        result["execution_time_ms"] = round(elapsed, 2)
        result["status"] = "success"

        _log_query_history(sql_text, dataset_id, user_id, round(elapsed, 2),
                           result.get("row_count", 0), "success", None)
        return result
    except Exception as e:
        elapsed = (time.time() - start) * 1000
        error_msg = str(e)
        _log_query_history(sql_text, dataset_id, user_id, round(elapsed, 2), 0, "error", error_msg)
        return {
            "columns": [], "rows": [], "row_count": 0,
            "execution_time_ms": round(elapsed, 2),
            "status": "error",
            "error_message": error_msg
        }
    finally:
        conn.close()


def _log_query_history(sql_text: str, dataset_id: Optional[int], user_id: Optional[int],
                       execution_time_ms: float, row_count: int, status: str,
                       error_message: Optional[str]):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO query_history (sql_text, dataset_id, user_id, execution_time_ms, row_count, status, error_message)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (sql_text, dataset_id, user_id, execution_time_ms, row_count, status, error_message)
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_all_queries(user_id: Optional[int] = None) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute(
            "SELECT * FROM saved_queries WHERE user_id = ? OR is_public = 1 ORDER BY created_at DESC",
            (user_id,)
        )
    else:
        cursor.execute("SELECT * FROM saved_queries WHERE is_public = 1 ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_query_by_id(query_id: int) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM saved_queries WHERE id = ?", (query_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def create_query(name: str, description: str, sql_text: str, dataset_id: Optional[int],
                 user_id: Optional[int], is_public: bool) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO saved_queries (name, description, sql_text, dataset_id, user_id, is_public)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (name, description, sql_text, dataset_id, user_id, int(is_public))
    )
    conn.commit()
    query_id = cursor.lastrowid
    conn.close()
    return {"id": query_id, "name": name, "description": description, "sql_text": sql_text}


def delete_query(query_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM saved_queries WHERE id = ?", (query_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def get_query_history(user_id: Optional[int] = None, limit: int = 50) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute(
            "SELECT * FROM query_history WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit)
        )
    else:
        cursor.execute(
            "SELECT * FROM query_history ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_table_schema(dataset_id: int) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    table_name = f"dataset_{dataset_id}"

    cursor.execute(f"SELECT * FROM \"{table_name}\" LIMIT 1")
    columns = [desc[0] for desc in cursor.description] if cursor.description else []

    cursor.execute(f"SELECT COUNT(*) as cnt FROM \"{table_name}\"")
    row_count = cursor.fetchone()["cnt"]
    conn.close()

    return {"table_name": table_name, "columns": columns, "row_count": row_count}