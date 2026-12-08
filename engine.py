# RR-DSS: Rule-Based Decision Engine

MIN_COVERAGE = 95
MIN_PASS_RATE = 90
PREFERRED_PASS_RATE = 95

DECISION_RULES = {
    "R01": "Required information missing or invalid",
    "R02": "Unresolved critical defects",
    "R03": "Test execution coverage below 95%",
    "R04": "Test pass rate below 90%",
    "R05": "Critical business requirements not satisfied",
    "R06": "UAT approval not obtained",
    "R07": "Security clearance not obtained",
    "R08": "Mandatory regulatory controls not satisfied",
    "R09": "Rollback plan not validated",
    "R10": "Unresolved high-severity defects",
    "R11": "Test pass rate below preferred threshold of 95%",
    "R12": "Business approval outstanding",
    "R13": "All release readiness criteria satisfied"
}


def assess_release(data):

    blockers = []
    warnings = []
    triggered_rules = []
    validation_errors = []

    coverage = None
    pass_rate = None

    numeric_fields = [
        "planned_tests",
        "executed_tests",
        "passed_tests",
        "critical_defects",
        "high_defects"
    ]

    approval_fields = [
        "critical_requirements",
        "uat_approval",
        "security_clearance",
        "regulatory_compliance",
        "rollback_ready",
        "business_approval"
    ]

    def add_rule(rule_id, category):
        triggered_rules.append(rule_id)

        message = (
            f"{rule_id}: {DECISION_RULES[rule_id]}"
        )

        if category == "blocker":
            blockers.append(message)
        else:
            warnings.append(message)

    # Validate numeric inputs

    for field in numeric_fields:
        value = data.get(field)

        if type(value) is not int or value < 0:
            validation_errors.append(
                f"Missing or invalid value: {field}"
            )

    # Validate approval inputs

    for field in approval_fields:
        if type(data.get(field)) is not bool:
            validation_errors.append(
                f"Missing or invalid value: {field}"
            )

    # Validate test figures

    valid_numbers = all(
        type(data.get(field)) is int
        and data[field] >= 0
        for field in numeric_fields
    )

    if valid_numbers:
        planned = data["planned_tests"]
        executed = data["executed_tests"]
        passed = data["passed_tests"]

        if planned == 0:
            validation_errors.append(
                "Planned tests must be greater than zero."
            )

        if executed > planned:
            validation_errors.append(
                "Executed tests cannot exceed planned tests."
            )

        if passed > executed:
            validation_errors.append(
                "Passed tests cannot exceed executed tests."
            )

    # R01: Invalid or missing information

    if validation_errors:
        add_rule("R01", "blocker")

        return {
            "recommendation": "NO-GO",
            "coverage": None,
            "pass_rate": None,
            "blockers": blockers,
            "warnings": warnings,
            "triggered_rules": triggered_rules,
            "validation_errors": validation_errors
        }

    # Calculate readiness metrics

    coverage = (executed / planned) * 100

    if executed > 0:
        pass_rate = (passed / executed) * 100

    # Mandatory release blockers

    if data["critical_defects"] > 0:
        add_rule("R02", "blocker")

    if coverage < MIN_COVERAGE:
        add_rule("R03", "blocker")

    if pass_rate is not None and pass_rate < MIN_PASS_RATE:
        add_rule("R04", "blocker")

    if not data["critical_requirements"]:
        add_rule("R05", "blocker")

    if not data["uat_approval"]:
        add_rule("R06", "blocker")

    if not data["security_clearance"]:
        add_rule("R07", "blocker")

    if not data["regulatory_compliance"]:
        add_rule("R08", "blocker")

    if not data["rollback_ready"]:
        add_rule("R09", "blocker")

    # Conditional release risks

    if data["high_defects"] > 0:
        add_rule("R10", "warning")

    if (
        pass_rate is not None
        and MIN_PASS_RATE <= pass_rate < PREFERRED_PASS_RATE
    ):
        add_rule("R11", "warning")

    if not data["business_approval"]:
        add_rule("R12", "warning")

    # Determine final recommendation

    if blockers:
        recommendation = "NO-GO"

    elif warnings:
        recommendation = "CONDITIONAL GO"

    else:
        recommendation = "GO"
        triggered_rules.append("R13")

    # Return assessment result

    return {
        "recommendation": recommendation,
        "coverage": round(coverage, 2),
        "pass_rate": (
            round(pass_rate, 2)
            if pass_rate is not None
            else None
        ),
        "blockers": blockers,
        "warnings": warnings,
        "triggered_rules": triggered_rules,
        "validation_errors": validation_errors
    }
