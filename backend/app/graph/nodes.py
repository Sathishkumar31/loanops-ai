from backend.app.graph.state import LoanWorkflowState
from backend.app.agents.intake_agent import validate_application
from backend.app.agents.kyc_agent import run_kyc_agent
from backend.app.agents.income_agent import run_income_agent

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