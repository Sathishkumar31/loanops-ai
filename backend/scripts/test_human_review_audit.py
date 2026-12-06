
from backend.app.services.human_review_audit import record_human_review


def main():
    loan_id = "LOAN-9851a7ff"
    thread_id = "LOANOPS-REVIEW-8073818e-7e42-415d-afb2-88c52f3cd83b"

    # Same decision should return the existing record.
    result = record_human_review(
        loan_id=loan_id,
        thread_id=thread_id,
        review_stage="kyc",
        decision="resolve_and_continue",
        reason="Integration test reviewer decision",
    )

    print("Duplicate submission:", result)

    assert result["status"] == "already_recorded"

    # A conflicting decision must be rejected.
    try:
        record_human_review(
            loan_id=loan_id,
            thread_id=thread_id,
            review_stage="kyc",
            decision="reject",
            reason="Conflicting decision test",
        )
    except ValueError as exc:
        print("Conflicting decision rejected:", exc)
    else:
        raise AssertionError("Conflicting decision was not rejected")

    print("\nHUMAN REVIEW AUDIT TESTS PASSED")


if __name__ == "__main__":
    main()
