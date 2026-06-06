import json
from typing import Optional

from database import get_connection


def get_all_reports(user_id: Optional[int] = None) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute(
            "SELECT * FROM reports WHERE user_id = ? OR is_public = 1 ORDER BY created_at DESC",
            (user_id,)
        )
    else:
        cursor.execute("SELECT * FROM reports WHERE is_public = 1 ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["charts"] = _get_report_charts(d["id"])
        result.append(d)
    return result


def get_report_by_id(report_id: int) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM reports WHERE id = ?", (report_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        d = dict(row)
        d["charts"] = _get_report_charts(d["id"])
        return d
    return None


def _get_report_charts(report_id: int) -> list:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT c.* FROM charts c
           JOIN report_charts rc ON c.id = rc.chart_id
           WHERE rc.report_id = ?
           ORDER BY rc.position""",
        (report_id,)
    )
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


def create_report(title: str, description: str, content_json: str,
                  chart_ids: list, user_id: Optional[int], is_public: bool) -> dict:
    conn = get_connection()
    cursor = conn.cursor()

    if isinstance(content_json, dict):
        content_json = json.dumps(content_json)

    cursor.execute(
        """INSERT INTO reports (title, description, content_json, user_id, is_public)
           VALUES (?, ?, ?, ?, ?)""",
        (title, description, content_json, user_id, int(is_public))
    )
    report_id = cursor.lastrowid

    for idx, chart_id in enumerate(chart_ids):
        cursor.execute(
            "INSERT INTO report_charts (report_id, chart_id, position) VALUES (?, ?, ?)",
            (report_id, chart_id, idx)
        )

    conn.commit()
    conn.close()
    return {"id": report_id, "title": title, "description": description}


def update_report(report_id: int, title: Optional[str] = None, description: Optional[str] = None,
                  content_json: Optional[str] = None, chart_ids: Optional[list] = None,
                  is_public: Optional[bool] = None) -> Optional[dict]:
    conn = get_connection()
    cursor = conn.cursor()

    updates = []
    params = []
    if title is not None:
        updates.append("title = ?")
        params.append(title)
    if description is not None:
        updates.append("description = ?")
        params.append(description)
    if content_json is not None:
        if isinstance(content_json, dict):
            content_json = json.dumps(content_json)
        updates.append("content_json = ?")
        params.append(content_json)
    if is_public is not None:
        updates.append("is_public = ?")
        params.append(int(is_public))

    if updates:
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(report_id)
        cursor.execute(f"UPDATE reports SET {', '.join(updates)} WHERE id = ?", params)

    if chart_ids is not None:
        cursor.execute("DELETE FROM report_charts WHERE report_id = ?", (report_id,))
        for idx, chart_id in enumerate(chart_ids):
            cursor.execute(
                "INSERT INTO report_charts (report_id, chart_id, position) VALUES (?, ?, ?)",
                (report_id, chart_id, idx)
            )

    conn.commit()
    conn.close()
    return get_report_by_id(report_id)


def delete_report(report_id: int) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM report_charts WHERE report_id = ?", (report_id,))
    cursor.execute("DELETE FROM reports WHERE id = ?", (report_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0