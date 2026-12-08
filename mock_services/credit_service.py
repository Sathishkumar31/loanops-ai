
MOCK_CREDIT_PROFILES = {
    "CUST-2001": {
        "credit_score": 760,
        "existing_monthly_obligations": 12000,
        "active_loans": 1,
        "currency": "INR",
        "provider": "MockCreditBureau",
    },
    "CUST-2002": {
        "credit_score": 620,
        "existing_monthly_obligations": 25000,
        "active_loans": 2,
        "currency": "INR",
        "provider": "MockCreditBureau",
    },
    "CUST-2003": {
        "credit_score": 710,
        "existing_monthly_obligations": 8000,
        "active_loans": 1,
        "currency": "INR",
        "provider": "MockCreditBureau",
    },
    "CUST-2004": {
        "credit_score": 580,
        "existing_monthly_obligations": 35000,
        "active_loans": 3,
        "currency": "INR",
        "provider": "MockCreditBureau",
    },
    "CUST-2005": {
    "credit_score": 620,
    "existing_monthly_obligations": 10000,
    "active_loans": 1,
    "currency": "INR",
    "provider": "MockCreditBureau",
    },
}


def get_credit_profile(customer_id: str) -> dict | None:
    profile = MOCK_CREDIT_PROFILES.get(customer_id)
    return profile.copy() if profile else None
