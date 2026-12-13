
from backend.app.graph import nodes


def test_investigation_node_persists_result(monkeypatch):
    state = {
        "loan_id": "LOAN-NODE-TEST-001",
        "customer_id": "CUST-2004",
        "kyc_result": {"status": "passed"},
        "income_result": {
            "status": "review",
            "declared_monthly_income": 100000,
            "average_bank_credits": 46000,
            "discrepancy_percentage": 54.0,
            "currency": "INR",
        },
        "risk_result": {"status": "passed"},
    }

    expected_persistence = {
        "case_id": "test-case-id",
        "loan_id": "LOAN-NODE-TEST-001",
        "status": "open",
        "finding_count": 1,
        "new_exceptions_created": 1,
    }

    def fake_persist(**kwargs):
        assert kwargs["loan_id"] == state["loan_id"]
        assert kwargs["customer_id"] == state["customer_id"]
        assert kwargs["investigation_result"]["finding_count"] == 1
        return expected_persistence

    monkeypatch.setattr(
        nodes,
        "persist_investigation_result",
        fake_persist,
    )

    result = nodes.investigation_node(state)

    assert result["current_step"] == "investigation"
    assert result["next_action"] == "continue"
    assert result["workflow_status"] == "investigation_findings_detected"
    assert result["investigation_result"]["persistence"] == expected_persistence
