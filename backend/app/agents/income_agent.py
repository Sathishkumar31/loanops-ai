from statistics import mean

from mock_services.income_service import get_income_records

DISCREPANCY_THRESHOLD = 0.20

def run_income_agent(customer_id: str) -> dict:

    record = get_income_records(customer_id)

    if record is None:
        return {
            "agent": "income",
            "status": "review",
            "errors": ["Income records not found"],
        }

    declared_income = record["declared_monthly_income"]
    bank_credits = record["monthly_bank_credits"]

    if not bank_credits:
        return {
            "agent": "income",
            "status": "review",
            "errors": ["No bank transaction history available"],
        }

    if (
        not isinstance(declared_income, (int, float))
        or isinstance(declared_income, bool)
        or declared_income <= 0
        or any(
            not isinstance(amount, (int, float))
            or isinstance(amount, bool)
            or amount < 0
            for amount in bank_credits
        )
    ):
        return {
            "agent": "income",
            "status": "review",
            "errors": ["Invalid income data"],
        }

    average_income = mean(bank_credits)

    discrepancy = abs(
        declared_income - average_income
    ) / declared_income

    status = (
        "passed"
        if discrepancy <= DISCREPANCY_THRESHOLD
        else "review"
    )

    return {
        "agent": "income",
        "status": status,
        "declared_monthly_income": declared_income,
        "average_bank_credits": round(average_income, 2),
        "discrepancy_percentage": round(discrepancy * 100, 2),
        "currency": record["currency"],
        "errors": (
            []
            if status == "passed"
            else ["Income discrepancy exceeds permitted threshold"]
        ),
    }