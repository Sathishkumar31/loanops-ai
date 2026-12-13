from backend.app.graph.state import LoanWorkflowState
from backend.app.agents.intake_agent import validate_application
from backend.app.agents.kyc_agent import run_kyc_agent
from backend.app.agents.income_agent import run_income_agent
from backend.app.agents.risk_agent import run_risk_agent
from backend.app.services.policy_engine import evaluate_loan_policy
from backend.app.agents.investigation_agent import run_investigation_agent
from backend.app.services.investigation_persistence import (
    persist_investigation_result,
)

def intake_node(state: LoanWorkflowState) -> dict:
    application = state.get("application_data", {})
    result = validate_application(application)

    if result["status"] == "passed":
        return {
            "intake_result": result,
            "current_step": "intake",
            "next_action": "continue",
            "workflow_status": "intake_completed",
        }

    return {
        "intake_result": result,
        "current_step": "intake",
        "next_action": "manual_review",
        "errors": result["errors"],
        "workflow_status": "intake_failed",
    }


def kyc_node(state: LoanWorkflowState) -> dict:
    application = state.get("application_data", {})
    result = run_kyc_agent(application)

    if result["status"] == "passed":
        return {
            "kyc_result": result,
            "current_step": "kyc",
            "next_action": "continue",
            "workflow_status": "kyc_completed",
        }

    return {
        "kyc_result": result,
        "current_step": "kyc",
        "next_action": "manual_review",
        "workflow_status": "kyc_review_required",
    }

def income_node(state: LoanWorkflowState) -> dict:
    customer_id = state.get("customer_id")

    result = run_income_agent(customer_id)

    if result["status"] == "passed":
        return {
            "income_result": result,
            "current_step": "income",
            "next_action": "continue",
            "workflow_status": "income_completed",
        }

    return {
        "income_result": result,
        "current_step": "income",
        "next_action": "manual_review",
        "workflow_status": "income_review_required",
    }

def risk_node(state: LoanWorkflowState) -> dict:
    customer_id = state.get("customer_id")
    income_result = state.get("income_result", {})
    application_data = state.get("application_data", {})

    result = run_risk_agent(
        customer_id=customer_id,
        income_result=income_result,
        application_data=application_data,
    )

    # A review indicator with calculated metrics can proceed
    # to policy evaluation. Missing assessment data cannot.
    assessment_available = (
        "metrics" in result and "credit_score" in result
    )

    return {
        "risk_result": result,
        "current_step": "risk",
        "next_action": (
            "continue" if assessment_available else "manual_review"
        ),
        "workflow_status": (
            "risk_assessment_completed"
            if assessment_available
            else "risk_review_required"
        ),
    }

def policy_node(state: LoanWorkflowState) -> dict:
    risk_result = state.get("risk_result", {})

    try:
        result = evaluate_loan_policy(risk_result)

    except ValueError as exc:
        result = {
            "policy_status": "review",
            "reason_codes": ["POLICY_EVALUATION_ERROR"],
            "human_review_required": True,
            "final_credit_decision": None,
            "errors": [str(exc)],
        }

    passed = result["policy_status"] == "pass"

    return {
        "policy_result": result,
        "current_step": "policy",
        "next_action": "continue" if passed else "manual_review",
        "workflow_status": (
            "policy_passed" if passed else "policy_review_required"
        ),
    }

def investigation_node(state: LoanWorkflowState) -> dict:
    result = run_investigation_agent(state)

    loan_id = state.get("loan_id")
    customer_id = state.get("customer_id")

    if not loan_id or not customer_id:
        raise ValueError(
            "Cannot persist investigation without loan_id and customer_id"
        )

    persistence_result = persist_investigation_result(
        loan_id=loan_id,
        customer_id=customer_id,
        investigation_result=result,
    )

    result["persistence"] = persistence_result

    has_findings = result.get("finding_count", 0) > 0

    return {
        "investigation_result": result,
        "current_step": "investigation",
        "next_action": "continue",
        "workflow_status": (
            "investigation_findings_detected"
            if has_findings
            else "investigation_completed"
        ),
    }