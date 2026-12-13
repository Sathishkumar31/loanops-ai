from uuid import uuid4
from backend.app.services.investigation_persistence import (
    persist_investigation_result,
    get_investigations_by_loan,
)

from sqlalchemy import select, update

from backend.app.database.models import (
    InvestigationCase,
    ExceptionRecord,
)
from backend.app.database.session import SessionLocal

def test_persist_investigation_result():
    loan_id = f"LOAN-INV-TEST-{uuid4().hex[:12]}"

    result = {
        "severity": "high",
        "findings": [
            {
                "finding_type": "INCOME_VERIFICATION_EXCEPTION",
                "severity": "high",
                "description": "Income discrepancy detected",
                "source": "income",
            }
        ],
    }

    saved = persist_investigation_result(
        loan_id=loan_id,
        customer_id="CUST-2004",
        investigation_result=result,
    )

    assert saved["loan_id"] == loan_id
    assert saved["finding_count"] == 1
    assert saved["new_exceptions_created"] == 1

    records = get_investigations_by_loan(loan_id)

    assert len(records) == 1
    assert records[0]["severity"] == "high"
    assert len(records[0]["exceptions"]) == 1


def test_duplicate_persistence_does_not_duplicate_exceptions():
    loan_id = f"LOAN-INV-TEST-{uuid4().hex[:12]}"

    result = {
        "severity": "medium",
        "findings": [
            {
                "finding_type": "CREDIT_RISK_EXCEPTION",
                "severity": "medium",
                "description": "Credit risk indicators detected",
                "source": "risk",
            }
        ],
    }

    first = persist_investigation_result(
        loan_id=loan_id,
        customer_id="CUST-2005",
        investigation_result=result,
    )

    second = persist_investigation_result(
        loan_id=loan_id,
        customer_id="CUST-2005",
        investigation_result=result,
    )

    assert first["case_id"] == second["case_id"]
    assert first["new_exceptions_created"] == 1
    assert second["new_exceptions_created"] == 0

    records = get_investigations_by_loan(loan_id)

    assert len(records) == 1
    assert len(records[0]["exceptions"]) == 1


def test_retry_preserves_resolved_exception():
    loan_id = f"LOAN-INV-TEST-{uuid4().hex[:12]}"

    result = {
        "severity": "high",
        "findings": [
            {
                "finding_type": "KYC_VERIFICATION_EXCEPTION",
                "severity": "high",
                "description": "KYC requires investigation",
                "source": "kyc",
            }
        ],
    }

    first = persist_investigation_result(
        loan_id=loan_id,
        customer_id="CUST-2003",
        investigation_result=result,
    )

    db = SessionLocal()

    try:
        exception = db.execute(
            select(ExceptionRecord).where(
                ExceptionRecord.case_id == first["case_id"]
            )
        ).scalar_one()

        db.execute(
            update(ExceptionRecord)
            .where(ExceptionRecord.exception_id == exception.exception_id)
            .values(
                status="resolved",
                resolution="Identity documents manually verified",
            )
        )

        db.execute(
            update(InvestigationCase)
            .where(InvestigationCase.case_id == first["case_id"])
            .values(status="resolved")
        )

        db.commit()

    finally:
        db.close()

    second = persist_investigation_result(
        loan_id=loan_id,
        customer_id="CUST-2003",
        investigation_result=result,
    )

    records = get_investigations_by_loan(loan_id)

    assert first["case_id"] == second["case_id"]
    assert records[0]["status"] == "resolved"
    assert records[0]["exceptions"][0]["status"] == "resolved"
    assert records[0]["exceptions"][0]["resolution"] == (
        "Identity documents manually verified"
    )
