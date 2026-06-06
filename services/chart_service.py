import json
from typing import Optional

from database import get_connection


def get_all_charts(user_id: Optional[int] = None) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute(
            "SELECT * FROM charts WHERE user_id = ? OR is_public = 1 ORDER BY created_at DESC",
            (user_id,)
        )
    else:
        cursor.execute("SELECT * FROM charts WHERE is_public = 1 ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        try:
            d["config_json"] = json.loads(d["config_json"]) if isinstance(d["config_json"], str) else d["config_json"]
        except Exception:
            pass
        result.append(d)
    return result


def get_chart_by_id(chart_id: int) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM charts WHERE id = ?", (chart_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        d = dict(row)
        try:
            d["config_json"] = json.loads(d["config_json"]) if isinstance(d["config_json"], str) else d["config_json"]
        except Exception:
            pass
        return d
    return None


def create_chart(name: str, description: str, chart_type: str, config_json: str,
                 dataset_id: Optional[int], query_id: Optional[int],
                 user_id: Optional[int], is_public: bool) -> dict:
    conn = get_connection()
    cursor = conn.cursor()

    if isinstance(config_json, dict):
        config_json = json.dumps(config_json)

    cursor.execute(
        """INSERT INTO charts (name, description, chart_type, config_json, dataset_id, query_id, user_id, is_public)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, description, chart_type, config_json, dataset_id, query_id, user_id, int(is_public))
    )
    conn.commit()
    chart_id = cursor.lastrowid
    conn.close()
    return {"id": chart_id, "name": name, "description": description, "chart_type": chart_type}


def update_chart(chart_id: int, name: Optional[str] = None, description: Optional[str] = None,
                 config_json: Optional[str] = None, is_public: Optional[bool] = None) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()

    updates = []
    params = []
    if name is not None:
        updates.append("name = ?")
        params.append(name)
    if description is not None:
        updates.append("description = ?")
        params.append(description)
    if config_json is not None:
        if isinstance(config_json, dict):
            config_json = json.dumps(config_json)
        updates.append("config_json = ?")
        params.append(config_json)
    if is_public is not None:
        updates.append("is_public = ?")
        params.append(int(is_public))

    if not updates:
        conn.close()
        return get_chart_by_id(chart_id)

    updates.append("updated_at = CURRENT_TIMESTAMP")
    params.append(chart_id)

    cursor.execute(f"UPDATE charts SET {', '.join(updates)} WHERE id = ?", params)
    conn.commit()
    conn.close()
    return get_chart_by_id(chart_id)


def delete_chart(chart_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM report_charts WHERE chart_id = ?", (chart_id,))
    cursor.execute("DELETE FROM charts WHERE id = ?", (chart_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0