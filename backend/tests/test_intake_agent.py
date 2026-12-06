from backend.app.agents.intake_agent import validate_application


def valid_application():
    return {
        "loan_id": "LOAN-1001",
        "customer_id": "CUST-1001",
        "requested_amount": 500000,
        "loan_type": "personal",
        "currency": "INR",
    }


def test_valid_application():
    result = validate_application(valid_application())

    assert result["status"] == "passed"
    assert result["agent"] == "intake"
    assert result["errors"] == []


def test_missing_customer_id():
    application = valid_application()
    del application["customer_id"]

    result = validate_application(application)

    assert result["status"] == "failed"
    assert any("customer_id" in error for error in result["errors"])


def test_invalid_loan_amount():
    application = valid_application()
    application["requested_amount"] = -5000

    result = validate_application(application)

    assert result["status"] == "failed"


def test_unsupported_loan_type():
    application = valid_application()
    application["loan_type"] = "unknown"

    result = validate_application(application)

    assert result["status"] == "failed"