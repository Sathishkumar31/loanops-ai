
from math import isfinite
from typing import Any


POLICY_VERSION = "1.0.0"

POLICY_RULES = {
    "minimum_credit_score": 650,
    "maximum_dti_percentage": 50.0,
    "minimum_disposable_income": 0.0,
}


def evaluate_loan_policy(risk_assessment: dict[str, Any]) -> dict:
    """
    Evaluate deterministic demonstration policy rules.

    This function does not approve, reject, sanction,
    or disburse a loan.
    """

    if not isinstance(risk_assessment, dict):
        raise ValueError("Risk assessment must be a dictionary")

    try:
        credit_score = risk_assessment["credit_score"]
        metrics = risk_assessment["metrics"]

        dti = metrics["dti_percentage"]
        disposable_income = metrics["disposable_monthly_income"]

    except (KeyError, TypeError):
        raise ValueError("Required risk assessment fields are missing")

    values = {
        "credit_score": credit_score,
        "dti_percentage": dti,
        "disposable_monthly_income": disposable_income,
    }

    for field, value in values.items():
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not isfinite(value)
        ):
            raise ValueError(f"{field} must be a finite number")

    if not 300 <= credit_score <= 900:
        raise ValueError("Credit score must be between 300 and 900")

    if dti < 0:
        raise ValueError("DTI percentage cannot be negative")

    reasons = []

    if credit_score < POLICY_RULES["minimum_credit_score"]:
        reasons.append("CREDIT_SCORE_BELOW_THRESHOLD")

    if dti > POLICY_RULES["maximum_dti_percentage"]:
        reasons.append("DTI_ABOVE_THRESHOLD")

    if disposable_income < POLICY_RULES["minimum_disposable_income"]:
        reasons.append("NEGATIVE_DISPOSABLE_INCOME")

    policy_status = "review" if reasons else "pass"

    return {
        "policy_version": POLICY_VERSION,
        "policy_status": policy_status,
        "policy_rules": POLICY_RULES.copy(),
        "reason_codes": reasons,
        "human_review_required": bool(reasons),
        "final_credit_decision": None,
    }
