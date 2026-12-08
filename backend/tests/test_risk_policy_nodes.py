
from backend.app.graph.nodes import risk_node, policy_node


def valid_state():
    return {
        "loan_id": "LOAN-TEST-001",
        "customer_id": "CUST-2001",
        "application_data": {
            "requested_amount": 300000,
            "loan_type": "personal",
            "currency": "INR",
        },
        "income_result": {
            "agent": "income",
            "status": "passed",
            "declared_monthly_income": 75000,
            "average_bank_credits": 75000,
            "discrepancy_percentage": 0,
            "currency": "INR",
            "errors": [],
        },
    }


def test_risk_node_creates_assessment():
    result = risk_node(valid_state())

    assert result["current_step"] == "risk"
    assert result["next_action"] == "continue"
    assert result["workflow_status"] == "risk_assessment_completed"
    assert "metrics" in result["risk_result"]


def test_risk_node_handles_missing_credit_profile():
    state = valid_state()
    state["customer_id"] = "CUST-9999"

    result = risk_node(state)

    assert result["next_action"] == "manual_review"
    assert result["workflow_status"] == "risk_review_required"


def test_policy_node_passes_low_risk_assessment():
    state = valid_state()
    risk_result = risk_node(state)["risk_result"]
    state["risk_result"] = risk_result

    result = policy_node(state)

    assert result["policy_result"]["policy_status"] == "pass"
    assert result["next_action"] == "continue"
    assert result["workflow_status"] == "policy_passed"


def test_policy_node_requires_review_for_low_credit_score():
    state = valid_state()
    state["customer_id"] = "CUST-2004"

    risk_result = risk_node(state)["risk_result"]
    state["risk_result"] = risk_result

    result = policy_node(state)

    assert result["policy_result"]["policy_status"] == "review"
    assert result["next_action"] == "manual_review"
    assert result["workflow_status"] == "policy_review_required"
