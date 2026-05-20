import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

DATABASE_PATH = Path(os.getenv("DATABASE_PATH", "cyberforensic.db"))


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS evidence_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                file_type TEXT NOT NULL,
                upload_time TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                indicators_json TEXT NOT NULL,
                parsed_preview TEXT NOT NULL,
                ai_analysis TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_evidence(record: dict[str, Any]) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO evidence_files (
                filename, stored_filename, file_hash, file_size, file_type,
                upload_time, risk_score, risk_level, indicators_json,
                parsed_preview, ai_analysis
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["filename"],
                record["stored_filename"],
                record["file_hash"],
                record["file_size"],
                record["file_type"],
                record["upload_time"],
                record["risk_score"],
                record["risk_level"],
                json.dumps(record["indicators"], ensure_ascii=False),
                record["parsed_preview"],
                record["ai_analysis"],
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_evidence(limit: int = 50) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, filename, file_hash, file_size, file_type, upload_time,
                   risk_score, risk_level, indicators_json
            FROM evidence_files
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    result: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["indicators"] = json.loads(item.pop("indicators_json"))
        result.append(item)
    return result


def get_evidence(evidence_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM evidence_files WHERE id = ?
            """,
            (evidence_id,),
        ).fetchone()

    if row is None:
        return None

    item = dict(row)
    item["indicators"] = json.loads(item.pop("indicators_json"))
    return item
