
from math import isfinite


PRODUCT_ASSUMPTIONS = {
    "personal": {
        "annual_interest_rate": 14.0,
        "tenure_months": 36,
    },
    "home": {
        "annual_interest_rate": 9.0,
        "tenure_months": 240,
    },
    "vehicle": {
        "annual_interest_rate": 10.0,
        "tenure_months": 60,
    },
    "business": {
        "annual_interest_rate": 13.0,
        "tenure_months": 60,
    },
}


def calculate_monthly_emi(
    principal: float,
    annual_interest_rate: float,
    tenure_months: int,
) -> float:
    """Calculate EMI using the standard reducing-balance formula."""

    if (
        not isinstance(principal, (int, float))
        or isinstance(principal, bool)
        or not isfinite(principal)
        or principal <= 0
    ):
        raise ValueError("Principal must be a positive finite number")

    if (
        not isinstance(annual_interest_rate, (int, float))
        or isinstance(annual_interest_rate, bool)
        or not isfinite(annual_interest_rate)
        or annual_interest_rate < 0
    ):
        raise ValueError("Interest rate must be a non-negative finite number")

    if (
        not isinstance(tenure_months, int)
        or isinstance(tenure_months, bool)
        or tenure_months <= 0
    ):
        raise ValueError("Tenure must be a positive integer")

    monthly_rate = annual_interest_rate / (12 * 100)

    if monthly_rate == 0:
        return round(principal / tenure_months, 2)

    factor = (1 + monthly_rate) ** tenure_months

    emi = (
        principal
        * monthly_rate
        * factor
        / (factor - 1)
    )

    return round(emi, 2)


def calculate_risk_metrics(
    monthly_income: float,
    existing_monthly_obligations: float,
    requested_amount: float,
    loan_type: str,
) -> dict:
    """Calculate affordability metrics without making a credit decision."""

    if loan_type not in PRODUCT_ASSUMPTIONS:
        raise ValueError("Unsupported loan type")

    values = {
        "monthly_income": monthly_income,
        "existing_monthly_obligations": existing_monthly_obligations,
        "requested_amount": requested_amount,
    }

    for field, value in values.items():
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not isfinite(value)
        ):
            raise ValueError(f"{field} must be a finite number")

    if monthly_income <= 0:
        raise ValueError("Monthly income must be positive")

    if existing_monthly_obligations < 0:
        raise ValueError("Existing obligations cannot be negative")

    if requested_amount <= 0:
        raise ValueError("Requested amount must be positive")

    assumptions = PRODUCT_ASSUMPTIONS[loan_type]

    proposed_emi = calculate_monthly_emi(
        principal=requested_amount,
        annual_interest_rate=assumptions["annual_interest_rate"],
        tenure_months=assumptions["tenure_months"],
    )

    total_monthly_debt = (
        existing_monthly_obligations + proposed_emi
    )

    dti_percentage = (
        total_monthly_debt / monthly_income
    ) * 100

    disposable_income = monthly_income - total_monthly_debt

    return {
        "loan_type": loan_type,
        "currency": "INR",
        "monthly_income": round(monthly_income, 2),
        "existing_monthly_obligations": round(
            existing_monthly_obligations, 2
        ),
        "requested_amount": round(requested_amount, 2),
        "annual_interest_rate": assumptions["annual_interest_rate"],
        "tenure_months": assumptions["tenure_months"],
        "proposed_monthly_emi": proposed_emi,
        "total_monthly_debt": round(total_monthly_debt, 2),
        "dti_percentage": round(dti_percentage, 2),
        "disposable_monthly_income": round(disposable_income, 2),
    }
