from backend.app.graph.workflow import build_loan_workflow


def run_workflow(customer_id):
    application = {
        "loan_id": "LOAN-4001",
        "customer_id": customer_id,
        "requested_amount": 500000,
        "loan_type": "personal",
        "currency": "INR",
    }

    workflow = build_loan_workflow()

    return workflow.invoke({
        "loan_id": "LOAN-4001",
        "customer_id": customer_id,
        "application_data": application,
        "workflow_status": "started",
    })


def test_three_agent_success():
    result = run_workflow("CUST-2001")

    assert result["intake_result"]["status"] == "passed"
    assert result["kyc_result"]["status"] == "passed"
    assert result["income_result"]["status"] == "passed"
    assert result["workflow_status"] == "policy_passed"
    assert "risk_result" in result
    assert "policy_result" in result
    assert result["policy_result"]["policy_status"] == "pass"


def test_income_discrepancy_routes_to_review():
    result = run_workflow("CUST-2004")

    assert result["kyc_result"]["status"] == "passed"
    assert result["income_result"]["status"] == "review"
    assert result["workflow_status"] == "income_review_required"
    assert result["next_action"] == "manual_review"


def test_failed_kyc_skips_income():
    result = run_workflow("CUST-2002")

    assert result["kyc_result"]["status"] == "failed"
    assert "income_result" not in result