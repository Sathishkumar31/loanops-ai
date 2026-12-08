
from typing import Any

from langchain_core.runnables import RunnableConfig
from langgraph.types import interrupt

from backend.app.services.human_review_audit import record_human_review


ALLOWED_DECISIONS = {
    "resolve_and_continue",
    "reject",
}


def run_human_review(
    state: dict[str, Any],
    config: RunnableConfig,
) -> dict[str, Any]:

    current_step = state.get("current_step", "unknown")

    review_request = {
        "loan_id": state.get("loan_id"),
        "review_required_at": current_step,
        "kyc_result": state.get("kyc_result"),
        "income_result": state.get("income_result"),
        "errors": state.get("errors", []),
        "allowed_decisions": sorted(ALLOWED_DECISIONS),
        "risk_result": state.get("risk_result"),
        "policy_result": state.get("policy_result"),
    }

    # Pause until a human submits a decision.
    human_response = interrupt(review_request)

    if not isinstance(human_response, dict):
        raise ValueError("Human response must be an object")

    decision = human_response.get("decision")
    reason = human_response.get("reason")

    if decision not in ALLOWED_DECISIONS:
        raise ValueError("Unsupported human review decision")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("A human review reason is required")

    loan_id = state.get("loan_id")
    thread_id = config.get("configurable", {}).get("thread_id")

    if not loan_id or not thread_id:
        raise ValueError("Loan ID or workflow thread ID is missing")

    reason = reason.strip()

    # Persist the validated decision before returning workflow state.
    audit_result = record_human_review(
        loan_id=loan_id,
        thread_id=str(thread_id),
        review_stage=current_step,
        decision=decision,
        reason=reason,
    )

    result = {
        "status": (
            "resolved"
            if decision == "resolve_and_continue"
            else "rejected"
        ),
        "decision": decision,
        "reason": reason,
        "reviewed_at_step": current_step,
        "audit": audit_result,
    }

    if decision == "reject":
        return {
            "human_review_result": result,
            "current_step": "human_review",
            "next_action": "stop",
            "workflow_status": "human_review_rejected",
        }

    return {
    "human_review_result": result,
    "current_step": "human_review",
    "next_action": (
        "stop"
        if current_step in {"risk", "policy"}
        else "continue"
    ),
    "workflow_status": "human_review_resolved",
    }
