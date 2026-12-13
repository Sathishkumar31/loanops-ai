
from uuid import uuid4

from sqlalchemy import select

from backend.app.database.models import (
    ExceptionRecord,
    InvestigationCase,
)
from backend.app.database.session import SessionLocal
from backend.app.services.exception_service import (
    list_exceptions,
    resolve_exception,
)
from backend.app.services.investigation_persistence import (
    persist_investigation_result,
)


def test_list_and_resolve_exception():
    loan_id = f"LOAN-EXC-TEST-{uuid4().hex[:10]}"

    result = {
        "severity": "high",
        "findings": [
            {
                "finding_type": "KYC_VERIFICATION_EXCEPTION",
                "severity": "high",
                "description": "KYC verification requires investigation",
                "source": "kyc",
            }
        ],
    }

    saved = persist_investigation_result(
        loan_id=loan_id,
        customer_id="CUST-2003",
        investigation_result=result,
    )

    db = SessionLocal()

    try:
        exception = db.execute(
            select(ExceptionRecord).where(
                ExceptionRecord.case_id == saved["case_id"]
            )
        ).scalar_one()

        exception_id = exception.exception_id
    finally:
        db.close()

    records = list_exceptions(status="open", severity="high")

    assert any(
        item["exception_id"] == str(exception_id)
        for item in records
    )

    resolved = resolve_exception(
        exception_id=exception_id,
        resolution="Identity documents manually verified",
    )

    assert resolved["status"] == "resolved"
    assert resolved["already_resolved"] is False

    repeated = resolve_exception(
        exception_id=exception_id,
        resolution="Different resolution attempt",
    )

    assert repeated["already_resolved"] is True
    assert repeated["resolution"] == (
        "Identity documents manually verified"
    )

    db = SessionLocal()

    try:
        case = db.get(InvestigationCase, saved["case_id"])
        assert case.status == "resolved"
    finally:
        db.close()


def test_resolve_unknown_exception_returns_none():
    result = resolve_exception(
        exception_id=uuid4(),
        resolution="Manual review completed",
    )

    assert result is None
