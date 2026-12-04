from src.payment_workflow import PaymentEvent, decide_payment


def test_high_value_event_is_held_and_audited() -> None:
    status, notification = decide_payment(PaymentEvent("evt-7", 12500, "USD", 10))
    assert status == "review"
    assert notification.action == "hold"
    assert notification.event_id == "evt-7"
