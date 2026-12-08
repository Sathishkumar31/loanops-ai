
import pytest

from backend.app.services.policy_engine import evaluate_loan_policy


def valid_risk_assessment():
    return {
        "agent": "risk",
        "status": "passed",
        "credit_score": 760,
        "metrics": {
            "dti_percentage": 35.5,
            "disposable_monthly_income": 25000,
        },
    }


def test_policy_passes_valid_assessment():
    result = evaluate_loan_policy(valid_risk_assessment())

    assert result["policy_status"] == "pass"
    assert result["human_review_required"] is False
    assert result["reason_codes"] == []
    assert result["final_credit_decision"] is None


def test_low_credit_score_requires_review():
    assessment = valid_risk_assessment()
    assessment["credit_score"] = 620

    result = evaluate_loan_policy(assessment)

    assert result["policy_status"] == "review"
    assert "CREDIT_SCORE_BELOW_THRESHOLD" in result["reason_codes"]


def test_high_dti_requires_review():
    assessment = valid_risk_assessment()
    assessment["metrics"]["dti_percentage"] = 55

    result = evaluate_loan_policy(assessment)

    assert result["policy_status"] == "review"
    assert "DTI_ABOVE_THRESHOLD" in result["reason_codes"]


def test_negative_disposable_income_requires_review():
    assessment = valid_risk_assessment()
    assessment["metrics"]["disposable_monthly_income"] = -1000

    result = evaluate_loan_policy(assessment)

    assert result["policy_status"] == "review"
    assert "NEGATIVE_DISPOSABLE_INCOME" in result["reason_codes"]


def test_multiple_policy_violations():
    assessment = valid_risk_assessment()
    assessment["credit_score"] = 600
    assessment["metrics"]["dti_percentage"] = 65
    assessment["metrics"]["disposable_monthly_income"] = -500

    result = evaluate_loan_policy(assessment)

    assert result["policy_status"] == "review"
    assert len(result["reason_codes"]) == 3


def test_invalid_credit_score():
    assessment = valid_risk_assessment()
    assessment["credit_score"] = 950

    with pytest.raises(ValueError):
        evaluate_loan_policy(assessment)


def test_missing_risk_metrics():
    assessment = {
        "agent": "risk",
        "credit_score": 760,
    }

    with pytest.raises(ValueError):
        evaluate_loan_policy(assessment)


@pytest.mark.parametrize(
    "field,value",
    [
        ("credit_score", True),
        ("credit_score", float("nan")),
    ],
)
def test_invalid_credit_score_values(field, value):
    assessment = valid_risk_assessment()
    assessment[field] = value

    with pytest.raises(ValueError):
        evaluate_loan_policy(assessment)
