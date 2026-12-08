from backend.app.graph.workflow import build_loan_workflow


def valid_application():
    return {
        "loan_id": "LOAN-2001",
        "customer_id": "CUST-2001",
        "requested_amount": 500000,
        "loan_type": "personal",
        "currency": "INR",
    }


def test_valid_application_workflow():
    workflow = build_loan_workflow()

    result = workflow.invoke({
        "loan_id": "LOAN-2001",
        "customer_id": "CUST-2001",
        "application_data": valid_application(),
        "workflow_status": "started",
    })

    assert result["intake_result"]["status"] == "passed"
    assert result["kyc_result"]["status"] == "passed"
    assert result["workflow_status"] == "policy_passed"
    assert "risk_result" in result
    assert "policy_result" in result
    assert result["policy_result"]["policy_status"] == "pass"
    assert result["income_result"]["status"] == "passed"


def test_invalid_application_workflow():
    workflow = build_loan_workflow()

    application = valid_application()
    application["requested_amount"] = -1000

    result = workflow.invoke({
        "loan_id": "LOAN-2001",
        "customer_id": "CUST-2001",
        "application_data": application,
        "workflow_status": "started",
    })

    assert result["intake_result"]["status"] == "failed"
    assert result["workflow_status"] == "intake_failed"
    assert result["next_action"] == "manual_review"
    assert "kyc_result" not in result