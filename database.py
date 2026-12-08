import sqlite3
import json

from datetime import datetime
from pathlib import Path

DB_NAME = Path(__file__).parent / "rr_dss.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application TEXT NOT NULL,
            version TEXT NOT NULL,
            assessor TEXT NOT NULL,
            assessment_date TEXT NOT NULL,
            coverage REAL,
            pass_rate REAL,
            recommendation TEXT NOT NULL,
            blockers TEXT,
            warnings TEXT,
            triggered_rules TEXT,
            input_data TEXT,
            validation_errors TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_assessment(
    application,
    version,
    assessor,
    data,
    result
):

    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO assessments (
            application,
            version,
            assessor,
            assessment_date,
            coverage,
            pass_rate,
            recommendation,
            blockers,
            warnings,
            triggered_rules,
            input_data,
            validation_errors
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        application,
        version,
        assessor,
        datetime.now().isoformat(timespec="seconds"),
        result["coverage"],
        result["pass_rate"],
        result["recommendation"],
        json.dumps(result["blockers"]),
        json.dumps(result["warnings"]),
        json.dumps(result["triggered_rules"]),
        json.dumps(data),
        json.dumps(result["validation_errors"])
    ))

    assessment_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return assessment_id


def get_assessments():

    conn = get_connection()

    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT *
        FROM assessments
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def get_dashboard_stats():

    assessments = get_assessments()

    return {
        "total": len(assessments),

        "go": sum(
            a["recommendation"] == "GO"
            for a in assessments
        ),

        "conditional": sum(
            a["recommendation"] == "CONDITIONAL GO"
            for a in assessments
        ),

        "no_go": sum(
            a["recommendation"] == "NO-GO"
            for a in assessments
        )
    }
