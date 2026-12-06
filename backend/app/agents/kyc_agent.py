from typing import Any

from mock_services.kyc_service import verify_identity


def run_kyc_agent(
    application: dict[str, Any],
) -> dict[str, Any]:

    customer_id = application.get("customer_id")

    if not customer_id:
        return {
            "agent": "kyc",
            "status": "failed",
            "errors": ["Customer ID is missing"],
        }

    verification = verify_identity(customer_id)

    verification_status = verification["verification_status"]

    if verification_status == "verified":
        status = "passed"
        errors = []

    elif verification_status == "pending":
        status = "review"
        errors = ["KYC verification is pending"]

    else:
        status = "failed"
        errors = ["Identity verification failed or record not found"]

    return {
        "agent": "kyc",
        "status": status,
        "customer_id": customer_id,
        "verification": verification,
        "errors": errors,
    }