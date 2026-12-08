MOCK_KYC_RECORDS = {
    "CUST-2001": {
        "verification_status": "verified",
        "identity_match": True,
        "provider": "MockKYC",
    },
    "CUST-2002": {
        "verification_status": "failed",
        "identity_match": False,
        "provider": "MockKYC",
    },
    "CUST-2003": {
        "verification_status": "pending",
        "identity_match": None,
        "provider": "MockKYC",
    },
    "CUST-2004": {
    "verification_status": "verified",
    "identity_match": True,
    "provider": "MockKYC",
    },
    "CUST-2005": {
    "verification_status": "verified",
    "identity_match": True,
    "provider": "MockKYC",
    },
}


def verify_identity(customer_id: str) -> dict:
    record = MOCK_KYC_RECORDS.get(customer_id)

    if record is None:
        return {
            "verification_status": "not_found",
            "identity_match": False,
            "provider": "MockKYC",
        }

    return record.copy()