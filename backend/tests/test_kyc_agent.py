from backend.app.agents.kyc_agent import run_kyc_agent


def test_verified_customer():
    result = run_kyc_agent({
        "customer_id": "CUST-2001",
    })

    assert result["status"] == "passed"
    assert result["verification"]["identity_match"] is True


def test_failed_kyc():
    result = run_kyc_agent({
        "customer_id": "CUST-2002",
    })

    assert result["status"] == "failed"


def test_pending_kyc():
    result = run_kyc_agent({
        "customer_id": "CUST-2003",
    })

    assert result["status"] == "review"


def test_unknown_customer():
    result = run_kyc_agent({
        "customer_id": "CUST-UNKNOWN",
    })

    assert result["status"] == "failed"


def test_missing_customer_id():
    result = run_kyc_agent({})

    assert result["status"] == "failed"