from dataclasses import dataclass


@dataclass(frozen=True)
class PaymentEvent:
    event_id: str
    amount: int
    currency: str
    risk_score: int


@dataclass(frozen=True)
class AuditNotification:
    event_id: str
    action: str
    message: str


def decide_payment(event: PaymentEvent) -> tuple[str, AuditNotification]:
    if event.risk_score >= 70 or event.amount >= 10000:
        return "review", AuditNotification(event.event_id, "hold", "Payment requires review")
    return "approved", AuditNotification(event.event_id, "notify", "Payment approved")
