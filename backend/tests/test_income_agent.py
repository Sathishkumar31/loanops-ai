from backend.app.agents.income_agent import run_income_agent

def test_matching_income():
    result = run_income_agent("CUST-2001")

    assert result["status"] == "passed"
    assert result["average_bank_credits"] == 75000

def test_income_discrepancy():
    result = run_income_agent("CUST-2002")

    assert result["status"] == "review"
    assert result["discrepancy_percentage"] > 20

def test_unknown_customer():
    result = run_income_agent("CUST-UNKNOWN")

    assert result["status"] == "review"

def test_pending_customer_income():
    result = run_income_agent("CUST-2003")

    assert result["status"] == "passed"