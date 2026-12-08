
from mock_services.credit_service import get_credit_profile


def test_existing_customer_credit_profile():
    profile = get_credit_profile("CUST-2001")

    assert profile is not None
    assert profile["credit_score"] == 760
    assert profile["existing_monthly_obligations"] == 12000
    assert profile["provider"] == "MockCreditBureau"


def test_all_synthetic_customers_have_profiles():
    customer_ids = [
        "CUST-2001",
        "CUST-2002",
        "CUST-2003",
        "CUST-2004",
    ]

    for customer_id in customer_ids:
        profile = get_credit_profile(customer_id)

        assert profile is not None
        assert 300 <= profile["credit_score"] <= 900
        assert profile["existing_monthly_obligations"] >= 0


def test_unknown_customer_returns_none():
    assert get_credit_profile("CUST-9999") is None


def test_profile_is_returned_as_copy():
    profile = get_credit_profile("CUST-2001")
    profile["credit_score"] = 300

    original = get_credit_profile("CUST-2001")

    assert original["credit_score"] == 760
