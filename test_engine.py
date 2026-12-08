import pytest

from engine import assess_release


def base_data():

    return {
        "planned_tests": 100,
        "executed_tests": 100,
        "passed_tests": 98,
        "critical_defects": 0,
        "high_defects": 0,
        "critical_requirements": True,
        "uat_approval": True,
        "security_clearance": True,
        "regulatory_compliance": True,
        "rollback_ready": True,
        "business_approval": True
    }


SCENARIOS = [

    ("S01", {}, "GO", ["R13"]),

    ("S02", {
        "critical_defects": 1
    }, "NO-GO", ["R02"]),

    ("S03", {
        "executed_tests": 94,
        "passed_tests": 94
    }, "NO-GO", ["R03"]),

    ("S04", {
        "passed_tests": 89
    }, "NO-GO", ["R04"]),

    ("S05", {
        "critical_requirements": False
    }, "NO-GO", ["R05"]),

    ("S06", {
        "uat_approval": False
    }, "NO-GO", ["R06"]),

    ("S07", {
        "security_clearance": False
    }, "NO-GO", ["R07"]),

    ("S08", {
        "regulatory_compliance": False
    }, "NO-GO", ["R08"]),

    ("S09", {
        "rollback_ready": False
    }, "NO-GO", ["R09"]),

    ("S10", {
        "high_defects": 2
    }, "CONDITIONAL GO", ["R10"]),

    ("S11", {
        "passed_tests": 94
    }, "CONDITIONAL GO", ["R11"]),

    ("S12", {
        "business_approval": False
    }, "CONDITIONAL GO", ["R12"]),

    ("S13", {
        "critical_defects": 1,
        "high_defects": 2
    }, "NO-GO", ["R02", "R10"]),

    ("S14", {
        "security_clearance": None
    }, "NO-GO", ["R01"]),

    ("S15", {
        "executed_tests": 110
    }, "NO-GO", ["R01"]),

    ("S16", {
        "executed_tests": 95,
        "passed_tests": 95
    }, "GO", ["R13"]),

    ("S17", {
        "passed_tests": 90
    }, "CONDITIONAL GO", ["R11"]),

    ("S18", {
        "passed_tests": 95
    }, "GO", ["R13"]),

    ("S19", {
        "executed_tests": 0,
        "passed_tests": 0
    }, "NO-GO", ["R03"]),

    ("S20", {
        "critical_defects": 1,
        "high_defects": 2,
        "security_clearance": False,
        "rollback_ready": False,
        "business_approval": False
    }, "NO-GO", [
        "R02", "R07", "R09", "R10", "R12"
    ])
]


@pytest.mark.parametrize(
    "scenario_id, changes, expected, expected_rules",
    SCENARIOS,
    ids=[scenario[0] for scenario in SCENARIOS]
)
def test_release_scenario(
    scenario_id,
    changes,
    expected,
    expected_rules
):

    data = base_data()
    data.update(changes)

    result = assess_release(data)

    assert result["recommendation"] == expected

    assert set(result["triggered_rules"]) == set(
        expected_rules
    )


def test_decision_consistency():

    for _, changes, _, _ in SCENARIOS:

        data = base_data()
        data.update(changes)

        initial_result = assess_release(data)

        for _ in range(5):

            assert assess_release(data) == initial_result


def test_rule_coverage():

    exercised_rules = set()

    for _, changes, _, _ in SCENARIOS:

        data = base_data()
        data.update(changes)

        result = assess_release(data)

        exercised_rules.update(
            result["triggered_rules"]
        )

    expected_rules = {
        f"R{i:02d}" for i in range(1, 14)
    }

    assert exercised_rules == expected_rules


def test_blocker_detection():

    for _, changes, expected, _ in SCENARIOS:

        data = base_data()
        data.update(changes)

        result = assess_release(data)

        if expected == "NO-GO":

            assert len(result["blockers"]) > 0


def test_explanation_availability():

    for _, changes, expected, _ in SCENARIOS:

        data = base_data()
        data.update(changes)

        result = assess_release(data)

        if expected == "NO-GO":

            assert result["blockers"]

        elif expected == "CONDITIONAL GO":

            assert result["warnings"]

        else:

            assert "R13" in result["triggered_rules"]
