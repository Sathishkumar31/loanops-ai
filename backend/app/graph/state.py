from typing import Any, TypedDict


class LoanWorkflowState(TypedDict, total=False):
    # Application identifiers
    loan_id: str
    customer_id: str

    # Original application
    application_data: dict[str, Any]

    # Agent results
    intake_result: dict[str, Any]
    kyc_result: dict[str, Any]
    income_result: dict[str, Any]

        # Agent results
    intake_result: dict[str, Any]
    kyc_result: dict[str, Any]
    income_result: dict[str, Any]
    risk_result: dict[str, Any]
    policy_result: dict[str, Any]
    credit_result: dict[str, Any]
    investigation_result: dict[str, Any]

    # Workflow control
    current_step: str
    next_action: str
    errors: list[str]

    # Overall workflow status
    workflow_status: str


    #human_review
    human_review_request: dict[str, Any]
    human_review_result: dict[str, Any]

    # Risk and policy results
    risk_result: dict[str, Any]
    policy_result: dict[str, Any]
    credit_result: dict[str, Any]