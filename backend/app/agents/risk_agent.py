
from mock_services.credit_service import get_credit_profile
from backend.app.services.risk_calculator import calculate_risk_metrics


def run_risk_agent(
    customer_id: str,
    income_result: dict,
    application_data: dict,
) -> dict:
    """
    Combine income and credit evidence into a deterministic
    risk assessment. This agent does not approve or reject loans.
    """

    if not isinstance(income_result, dict):
        return {
            "agent": "risk",
            "status": "review",
            "errors": ["Income assessment is unavailable"],
        }

    if income_result.get("status") != "passed":
        return {
            "agent": "risk",
            "status": "review",
            "errors": ["Income verification must pass before risk assessment"],
        }

    profile = get_credit_profile(customer_id)

    if profile is None:
        return {
            "agent": "risk",
            "status": "review",
            "errors": ["Credit profile not found"],
        }

    try:
        metrics = calculate_risk_metrics(
            monthly_income=income_result["average_bank_credits"],
            existing_monthly_obligations=profile[
                "existing_monthly_obligations"
            ],
            requested_amount=application_data["requested_amount"],
            loan_type=application_data["loan_type"],
        )
    except (KeyError, TypeError, ValueError) as exc:
        return {
            "agent": "risk",
            "status": "review",
            "errors": [f"Risk calculation could not be completed: {exc}"],
        }

    credit_score = profile["credit_score"]

    risk_indicators = []

    if credit_score < 650:
        risk_indicators.append("LOW_CREDIT_SCORE")

    if metrics["dti_percentage"] > 50:
        risk_indicators.append("HIGH_DTI")

    if metrics["disposable_monthly_income"] < 0:
        risk_indicators.append("NEGATIVE_DISPOSABLE_INCOME")

    status = "review" if risk_indicators else "passed"

    return {
        "agent": "risk",
        "status": status,
        "customer_id": customer_id,
        "credit_score": credit_score,
        "credit_profile_provider": profile["provider"],
        "active_loans": profile["active_loans"],
        "risk_indicators": risk_indicators,
        "metrics": metrics,
        "errors": (
            ["Risk indicators require policy evaluation"]
            if risk_indicators
            else []
        ),
    }
