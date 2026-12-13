
from typing import Any


def investigate_loan_evidence(
    customer_id: str,
    kyc_result: dict[str, Any] | None,
    income_result: dict[str, Any] | None,
    risk_result: dict[str, Any] | None,
    human_review_result: dict[str, Any] | None = None,
) -> dict[str, Any]:
    findings = []

    reviewed_stage = (
    human_review_result.get("reviewed_at_step")
    if isinstance(human_review_result, dict)
    and human_review_result.get("status") == "resolved"
    else None
    )

    # KYC evidence
    if not isinstance(kyc_result, dict):
        findings.append({
            "finding_type": "MISSING_KYC_EVIDENCE",
            "severity": "high",
            "description": "KYC verification evidence is unavailable.",
            "source": "kyc",
        })
    elif (
        kyc_result.get("status") != "passed"
        and reviewed_stage != "kyc"
    ):
        findings.append({
            "finding_type": "KYC_VERIFICATION_EXCEPTION",
            "severity": "high",
            "description": "KYC verification requires further review.",
            "source": "kyc",
            "evidence": kyc_result.get("verification"),
        })

    # Income evidence
    if not isinstance(income_result, dict):
        findings.append({
            "finding_type": "MISSING_INCOME_EVIDENCE",
            "severity": "high",
            "description": "Income verification evidence is unavailable.",
            "source": "income",
        })
    elif (
        income_result.get("status") != "passed"
        and reviewed_stage != "income"
    ):
        discrepancy = income_result.get("discrepancy_percentage")

        findings.append({
            "finding_type": "INCOME_VERIFICATION_EXCEPTION",
            "severity": "high",
            "description": "Declared income and observed bank credits require investigation.",
            "source": "income",
            "evidence": {
                "declared_monthly_income": income_result.get(
                    "declared_monthly_income"
                ),
                "average_bank_credits": income_result.get(
                    "average_bank_credits"
                ),
                "discrepancy_percentage": discrepancy,
                "currency": income_result.get("currency", "INR"),
            },
        })

    # Credit risk evidence
    if not isinstance(risk_result, dict):
        findings.append({
            "finding_type": "MISSING_RISK_EVIDENCE",
            "severity": "medium",
            "description": "Credit risk assessment evidence is unavailable.",
            "source": "risk",
        })
    elif risk_result.get("status") != "passed":
        findings.append({
            "finding_type": "CREDIT_RISK_EXCEPTION",
            "severity": "medium",
            "description": "Credit risk indicators require further investigation.",
            "source": "risk",
            "evidence": {
                "credit_score": risk_result.get("credit_score"),
                "risk_indicators": risk_result.get("risk_indicators", []),
                "metrics": risk_result.get("metrics"),
            },
        })

    severity_order = {
        "low": 1,
        "medium": 2,
        "high": 3,
        "critical": 4,
    }

    overall_severity = (
        max(
            (finding["severity"] for finding in findings),
            key=lambda severity: severity_order[severity],
        )
        if findings
        else "low"
    )

    return {
        "customer_id": customer_id,
        "status": "investigation_required" if findings else "clear",
        "severity": overall_severity,
        "finding_count": len(findings),
        "findings": findings,
    }
