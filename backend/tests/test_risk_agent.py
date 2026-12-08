
import pytest

from backend.app.agents.risk_agent import run_risk_agent


def get_valid_income_result():
    return {
        "agent": "income",
        "status": "passed",
        "declared_monthly_income": 75000,
        "average_bank_credits": 75000,
        "discrepancy_percentage": 0,
        "currency": "INR",
        "errors": [],
    }


def get_application_data():
    return {
        "requested_amount": 300000,
        "loan_type": "personal",
        "currency": "INR",
    }


def test_low_risk_customer_assessment():
    result = run_risk_agent(
        customer_id="CUST-2001",
        income_result=get_valid_income_result(),
        application_data=get_application_data(),
    )

    assert result["agent"] == "risk"
    assert result["status"] == "passed"
    assert result["credit_score"] == 760
    assert result["risk_indicators"] == []
    assert result["metrics"]["dti_percentage"] > 0


def test_low_credit_score_requires_review():
    result = run_risk_agent(
        customer_id="CUST-2004",
        income_result=get_valid_income_result(),
        application_data=get_application_data(),
    )

    assert result["status"] == "review"
    assert "LOW_CREDIT_SCORE" in result["risk_indicators"]


def test_income_not_passed_requires_review():
    income_result = get_valid_income_result()
    income_result["status"] = "review"

    result = run_risk_agent(
        customer_id="CUST-2001",
        income_result=income_result,
        application_data=get_application_data(),
    )

    assert result["status"] == "review"
    assert result["credit_score"] if "credit_score" in result else True
    assert "Income verification must pass before risk assessment" in result["errors"]


def test_missing_credit_profile_requires_review():
    result = run_risk_agent(
        customer_id="CUST-9999",
        income_result=get_valid_income_result(),
        application_data=get_application_data(),
    )

    assert result["status"] == "review"
    assert "Credit profile not found" in result["errors"]


def test_invalid_application_amount_requires_review():
    application = get_application_data()
    application["requested_amount"] = -1000

    result = run_risk_agent(
        customer_id="CUST-2001",
        income_result=get_valid_income_result(),
        application_data=application,
    )

    assert result["status"] == "review"
    assert "Risk calculation could not be completed" in result["errors"][0]


def test_risk_assessment_contains_credit_evidence():
    result = run_risk_agent(
        customer_id="CUST-2001",
        income_result=get_valid_income_result(),
        application_data=get_application_data(),
    )

    assert result["credit_profile_provider"] == "MockCreditBureau"
    assert result["active_loans"] == 1
    assert "metrics" in result
    assert "proposed_monthly_emi" in result["metrics"]
    assert "dti_percentage" in result["metrics"]
