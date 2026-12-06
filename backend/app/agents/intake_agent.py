from typing import Any


SUPPORTED_LOAN_TYPES = {
    "personal",
    "home",
    "vehicle",
    "business",
}

SUPPORTED_CURRENCIES = {"INR"}


def validate_application(
    application: dict[str, Any],
) -> dict[str, Any]:

    errors = []

    required_fields = [
        "loan_id",
        "customer_id",
        "requested_amount",
        "loan_type",
        "currency",
    ]

    for field in required_fields:
        if field not in application or application[field] is None:
            errors.append(f"Missing required field: {field}")

    if errors:
        return {
            "agent": "intake",
            "status": "failed",
            "errors": errors,
        }

    amount = application["requested_amount"]

    if not isinstance(amount, (int, float)) or isinstance(amount, bool):
        errors.append("Requested amount must be numeric")
    elif amount <= 0:
        errors.append("Requested amount must be greater than zero")

    loan_type = application["loan_type"]

    if loan_type not in SUPPORTED_LOAN_TYPES:
        errors.append(f"Unsupported loan type: {loan_type}")

    currency = application["currency"]

    if currency not in SUPPORTED_CURRENCIES:
        errors.append(f"Unsupported currency: {currency}")

    return {
        "agent": "intake",
        "status": "passed" if not errors else "failed",
        "loan_id": application["loan_id"],
        "customer_id": application["customer_id"],
        "errors": errors,
    }