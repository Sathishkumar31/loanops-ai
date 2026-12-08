
import pytest

from backend.app.services.risk_calculator import (
    calculate_monthly_emi,
    calculate_risk_metrics,
)


def test_zero_interest_emi():
    result = calculate_monthly_emi(
        principal=120000,
        annual_interest_rate=0,
        tenure_months=12,
    )
    assert result == 10000.00


def test_personal_loan_emi():
    result = calculate_monthly_emi(
        principal=500000,
        annual_interest_rate=14,
        tenure_months=36,
    )
    assert result > 0
    assert result == pytest.approx(17088.0, abs=2.0)


def test_dti_calculation():
    result = calculate_risk_metrics(
        monthly_income=60000,
        existing_monthly_obligations=5000,
        requested_amount=300000,
        loan_type="personal",
    )

    assert result["monthly_income"] == 60000
    assert result["existing_monthly_obligations"] == 5000
    assert result["proposed_monthly_emi"] > 0

    expected_dti = (
        result["total_monthly_debt"] / 60000
    ) * 100

    assert result["dti_percentage"] == round(expected_dti, 2)


def test_disposable_income_calculation():
    result = calculate_risk_metrics(
        monthly_income=60000,
        existing_monthly_obligations=5000,
        requested_amount=300000,
        loan_type="personal",
    )

    expected = (
        60000 - result["total_monthly_debt"]
    )

    assert result["disposable_monthly_income"] == round(expected, 2)


@pytest.mark.parametrize(
    "principal,rate,tenure",
    [
        (0, 10, 12),
        (-1000, 10, 12),
        (1000, -1, 12),
        (1000, 10, 0),
        (True, 10, 12),
    ],
)
def test_invalid_emi_inputs(principal, rate, tenure):
    with pytest.raises(ValueError):
        calculate_monthly_emi(principal, rate, tenure)


def test_invalid_loan_type():
    with pytest.raises(ValueError):
        calculate_risk_metrics(
            monthly_income=60000,
            existing_monthly_obligations=0,
            requested_amount=100000,
            loan_type="unknown",
        )


def test_negative_existing_obligations():
    with pytest.raises(ValueError):
        calculate_risk_metrics(
            monthly_income=60000,
            existing_monthly_obligations=-1000,
            requested_amount=100000,
            loan_type="personal",
        )
