from backend.app.graph.workflow import build_loan_workflow


def make_application(customer_id, amount=500000):
    return {
        "loan_id": "LOAN-3001",
        "customer_id": customer_id,
        "requested_amount": amount,
        "loan_type": "personal",
        "currency": "INR",
    }


def run_workflow(customer_id, amount=500000):
    application = make_application(customer_id, amount)
    workflow = build_loan_workflow()

    return workflow.invoke({
        "loan_id": application["loan_id"],
        "customer_id": application["customer_id"],
        "application_data": application,
        "workflow_status": "started",
    })


def test_intake_and_kyc_success():
    result = run_workflow("CUST-2001")

    assert result["intake_result"]["status"] == "passed"
    assert result["kyc_result"]["status"] == "passed"
    assert result["income_result"]["status"] == "passed"
    assert result["workflow_status"] == "policy_passed"
    assert "risk_result" in result
    assert "policy_result" in result
    assert result["policy_result"]["policy_status"] == "pass"


def test_kyc_failure_routes_to_review():
    result = run_workflow("CUST-2002")

    assert result["kyc_result"]["status"] == "failed"
    assert result["next_action"] == "manual_review"
    assert result["workflow_status"] == "kyc_review_required"


def test_pending_kyc_routes_to_review():
    result = run_workflow("CUST-2003")

    assert result["kyc_result"]["status"] == "review"
    assert result["next_action"] == "manual_review"


def test_invalid_intake_does_not_run_kyc():
    result = run_workflow("CUST-2001", amount=-1000)

    assert result["intake_result"]["status"] == "failed"
    assert "kyc_result" not in result