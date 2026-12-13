
from typing import Any

from backend.app.services.investigation_engine import (
    investigate_loan_evidence,
)


def run_investigation_agent(
    state: dict[str, Any],
) -> dict[str, Any]:
    customer_id = state.get("customer_id")

    if not customer_id:
        return {
            "agent": "investigation",
            "status": "review",
            "errors": ["Customer ID is missing"],
            "investigation_result": None,
        }

    try:
        result = investigate_loan_evidence(
            customer_id=customer_id,
            kyc_result=state.get("kyc_result"),
            income_result=state.get("income_result"),
            risk_result=state.get("risk_result"),
            human_review_result=state.get("human_review_result"),
        )

        return {
            "agent": "investigation",
            **result,
            "errors": [],
        }

    except (TypeError, ValueError, KeyError) as exc:
        return {
            "agent": "investigation",
            "status": "review",
            "errors": [str(exc)],
            "investigation_result": None,
        }
