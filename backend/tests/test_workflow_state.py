from backend.app.graph.state import LoanWorkflowState


def test_loan_workflow_state_creation():
    state: LoanWorkflowState = {
        "loan_id": "LOAN-1001",
        "customer_id": "CUST-1001",
        "application_data": {
            "requested_amount": 500000,
            "currency": "INR",
        },
        "workflow_status": "started",
    }

    assert state["loan_id"] == "LOAN-1001"
    assert state["application_data"]["requested_amount"] == 500000
    assert state["workflow_status"] == "started"