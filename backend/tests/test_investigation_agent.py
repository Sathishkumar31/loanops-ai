
from backend.app.agents.investigation_agent import (
    run_investigation_agent,
)


def test_investigation_agent_returns_clear_result():
    state = {
        "customer_id": "CUST-2001",
        "kyc_result": {"status": "passed"},
        "income_result": {"status": "passed"},
        "risk_result": {"status": "passed"},
    }

    result = run_investigation_agent(state)

    assert result["agent"] == "investigation"
    assert result["status"] == "clear"
    assert result["finding_count"] == 0


def test_investigation_agent_detects_income_exception():
    state = {
        "customer_id": "CUST-2004",
        "kyc_result": {"status": "passed"},
        "income_result": {
            "status": "review",
            "declared_monthly_income": 100000,
            "average_bank_credits": 46000,
            "discrepancy_percentage": 54.0,
            "currency": "INR",
        },
        "risk_result": {"status": "passed"},
    }

    result = run_investigation_agent(state)

    assert result["status"] == "investigation_required"
    assert result["finding_count"] == 1


def test_investigation_agent_requires_customer_id():
    result = run_investigation_agent({})

    assert result["agent"] == "investigation"
    assert result["status"] == "review"
    assert "Customer ID is missing" in result["errors"]
