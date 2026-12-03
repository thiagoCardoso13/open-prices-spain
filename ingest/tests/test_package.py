from price_tracker import USER_AGENT


def test_user_agent_identifies_the_client():
    assert "price-tracker" in USER_AGENT
