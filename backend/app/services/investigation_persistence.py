
from uuid import uuid5, NAMESPACE_URL

from sqlalchemy import select, func, case
from sqlalchemy.dialects.postgresql import insert

from backend.app.database.models import (
    InvestigationCase,
    ExceptionRecord,
)
from backend.app.database.session import SessionLocal


def persist_investigation_result(
    loan_id: str,
    customer_id: str,
    investigation_result: dict,
) -> dict:
    if not loan_id or not customer_id:
        raise ValueError("Loan ID and customer ID are required")

    if not isinstance(investigation_result, dict):
        raise ValueError("Investigation result must be a dictionary")

    findings = investigation_result.get("findings", [])

    if not isinstance(findings, list):
        raise ValueError("Investigation findings must be a list")

    for finding in findings:
        if not isinstance(finding, dict):
            raise ValueError("Each investigation finding must be a dictionary")

    # Deterministic case ID: one investigation case per loan.
    case_id = uuid5(
        NAMESPACE_URL,
        f"loanops:investigation:{loan_id}",
    )

    severity = investigation_result.get("severity", "low")
    case_status = "open" if findings else "completed"

    summary = (
        f"{len(findings)} finding(s) detected"
        if findings
        else "No investigation discrepancies identified"
    )

    db = SessionLocal()

    try:
        case_statement = (
            insert(InvestigationCase)
            .values(
                case_id=case_id,
                loan_id=loan_id,
                customer_id=customer_id,
                investigation_type="evidence_review",
                status=case_status,
                severity=severity,
                findings=findings,
                summary=summary,
            )
            .on_conflict_do_update(
                index_elements=[InvestigationCase.case_id],
                set_={
                    "findings": findings,
                    "severity": severity,
                    "summary": summary,
                    "status": case(
                        (
                            InvestigationCase.status == "resolved",
                            "resolved",
                        ),
                        else_=case_status,
                    ),
                    "updated_at": func.now(),
                },
            )
        )

        db.execute(case_statement)

        created_exceptions = 0

        for finding in findings:
            finding_type = finding.get(
                "finding_type",
                "UNCLASSIFIED_FINDING",
            )
            source = finding.get("source", "unknown")

            exception_id = uuid5(
                NAMESPACE_URL,
                f"loanops:exception:{case_id}:{finding_type}:{source}",
            )

            exception_statement = (
                insert(ExceptionRecord)
                .values(
                    exception_id=exception_id,
                    loan_id=loan_id,
                    case_id=case_id,
                    exception_type=finding_type,
                    severity=finding.get("severity", "medium"),
                    status="open",
                    description=finding.get(
                        "description",
                        "Investigation finding requires review",
                    ),
                )
                .on_conflict_do_nothing(
                    index_elements=[ExceptionRecord.exception_id]
                )
                .returning(ExceptionRecord.exception_id)
            )

            inserted_id = db.execute(
                exception_statement
            ).scalar_one_or_none()

            if inserted_id is not None:
                created_exceptions += 1

        db.commit()

        return {
            "case_id": str(case_id),
            "loan_id": loan_id,
            "status": case_status,
            "finding_count": len(findings),
            "new_exceptions_created": created_exceptions,
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_investigations_by_loan(loan_id: str) -> list[dict]:
    db = SessionLocal()

    try:
        cases = db.execute(
            select(InvestigationCase)
            .where(InvestigationCase.loan_id == loan_id)
            .order_by(InvestigationCase.created_at.desc())
        ).scalars().all()

        results = []

        for record in cases:
            exceptions = db.execute(
                select(ExceptionRecord)
                .where(ExceptionRecord.case_id == record.case_id)
                .order_by(ExceptionRecord.created_at.desc())
            ).scalars().all()

            results.append({
                "case_id": str(record.case_id),
                "loan_id": record.loan_id,
                "customer_id": record.customer_id,
                "investigation_type": record.investigation_type,
                "status": record.status,
                "severity": record.severity,
                "findings": record.findings,
                "summary": record.summary,
                "created_at": record.created_at.isoformat(),
                "updated_at": record.updated_at.isoformat(),
                "exceptions": [
                    {
                        "exception_id": str(exc.exception_id),
                        "exception_type": exc.exception_type,
                        "severity": exc.severity,
                        "status": exc.status,
                        "description": exc.description,
                        "resolution": exc.resolution,
                    }
                    for exc in exceptions
                ],
            })

        return results

    finally:
        db.close()
