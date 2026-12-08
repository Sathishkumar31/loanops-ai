MOCK_INCOME_RECORDS = {
    "CUST-2001": {
        "declared_monthly_income": 75000,
        "monthly_bank_credits": [74000, 76000, 75000],
        "currency": "INR",
    },
    "CUST-2002": {
        "declared_monthly_income": 100000,
        "monthly_bank_credits": [45000, 47000, 46000],
        "currency": "INR",
    },
    "CUST-2003": {
        "declared_monthly_income": 60000,
        "monthly_bank_credits": [59000, 61000, 60000],
        "currency": "INR",
    },
    "CUST-2004": {
    "declared_monthly_income": 100000,
    "monthly_bank_credits": [45000, 47000, 46000],
    "currency": "INR",
    },
    "CUST-2005": {
    "declared_monthly_income": 80000,
    "monthly_bank_credits": [79000, 81000, 80000],
    "currency": "INR",
    },
}


def get_income_records(customer_id: str) -> dict | None:
    record = MOCK_INCOME_RECORDS.get(customer_id)

    return record.copy() if record else None