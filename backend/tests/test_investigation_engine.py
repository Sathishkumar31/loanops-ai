
from backend.app.services.investigation_engine import investigate_loan_evidence


def test_clean_evidence_returns_clear():
    result = investigate_loan_evidence(
        customer_id="CUST-2001",
        kyc_result={"status": "passed"},
        income_result={"status": "passed"},
        risk_result={"status": "passed"},
    )

    assert result["status"] == "clear"
    assert result["severity"] == "low"
    assert result["finding_count"] == 0


def test_kyc_exception_is_detected():
    result = investigate_loan_evidence(
        customer_id="CUST-2003",
        kyc_result={
            "status": "review",
            "verification": {"verification_status": "pending"},
        },
        income_result={"status": "passed"},
        risk_result={"status": "passed"},
    )

    assert result["status"] == "investigation_required"
    assert result["finding_count"] == 1
    assert result["findings"][0]["finding_type"] == (
        "KYC_VERIFICATION_EXCEPTION"
    )
    assert result["severity"] == "high"


def test_income_discrepancy_is_detected():
    result = investigate_loan_evidence(
        customer_id="CUST-2004",
        kyc_result={"status": "passed"},
        income_result={
            "status": "review",
            "declared_monthly_income": 100000,
            "average_bank_credits": 46000,
            "discrepancy_percentage": 54.0,
            "currency": "INR",
        },
        risk_result={"status": "passed"},
    )

    assert result["finding_count"] == 1
    assert result["findings"][0]["finding_type"] == (
        "INCOME_VERIFICATION_EXCEPTION"
    )
    assert result["findings"][0]["evidence"]["discrepancy_percentage"] == 54.0


def test_multiple_exceptions_are_aggregated():
    result = investigate_loan_evidence(
        customer_id="CUST-2005",
        kyc_result={"status": "passed"},
        income_result={"status": "passed"},
        risk_result={
            "status": "review",
            "credit_score": 620,
            "risk_indicators": ["LOW_CREDIT_SCORE"],
        },
    )

    assert result["finding_count"] == 1
    assert result["findings"][0]["finding_type"] == (
        "CREDIT_RISK_EXCEPTION"
    )


def test_missing_evidence_is_detected():
    result = investigate_loan_evidence(
        customer_id="CUST-UNKNOWN",
        kyc_result=None,
        income_result=None,
        risk_result=None,
    )

    assert result["finding_count"] == 3
    assert result["severity"] == "high"
    assert result["status"] == "investigation_required"
