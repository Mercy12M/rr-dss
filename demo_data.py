import json
from datetime import datetime

from engine import assess_release
from database import get_connection


DEMO_ASSESSOR = "RR-DSS Demo"


DEMO_SCENARIOS = [
    ("Digital Account Opening", 100, 100, 98, 0, 0),
    ("Mobile Banking", 200, 200, 196, 0, 0),
    ("Internet Banking", 150, 150, 147, 0, 0),
    ("Customer Verification", 100, 100, 96, 0, 2),
    ("Loan Origination", 100, 100, 93, 0, 0),
    ("Card Management", 100, 100, 98, 0, 1),
    ("Fund Transfer", 200, 200, 198, 1, 0),
    ("Backoffice Administration", 100, 85, 83, 0, 0),
    ("Payment Gateway", 100, 100, 85, 0, 0),
    ("Core Banking Integration", 200, 200, 195, 0, 0)
]


def load_demo_data():

    added = 0
    conn = get_connection()

    try:

        conn.execute("BEGIN IMMEDIATE")

        for scenario in DEMO_SCENARIOS:

            name, planned, executed, passed, critical, high = scenario

            version = "DEMO-1.0"

            existing = conn.execute("""
                SELECT id FROM assessments
                WHERE application = ?
                AND version = ?
                AND assessor = ?
            """, (name, version, DEMO_ASSESSOR)).fetchone()

            if existing:
                continue

            data = {
                "planned_tests": planned,
                "executed_tests": executed,
                "passed_tests": passed,
                "critical_defects": critical,
                "high_defects": high,
                "critical_requirements": True,
                "uat_approval": True,
                "security_clearance": True,
                "regulatory_compliance": True,
                "rollback_ready": True,
                "business_approval": True
            }

            result = assess_release(data)

            conn.execute("""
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
                name,
                version,
                DEMO_ASSESSOR,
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

            added += 1

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    return added
