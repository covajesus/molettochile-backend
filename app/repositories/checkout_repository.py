from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import CheckoutSession


class CheckoutRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, row: CheckoutSession) -> CheckoutSession:
        self.session.add(row)
        self.session.flush()
        return row

    def get_by_reference(self, reference: str) -> CheckoutSession | None:
        return self.session.scalar(
            select(CheckoutSession).where(CheckoutSession.reference == reference)
        )

    def get_by_external_id(self, external_order_id: str) -> CheckoutSession | None:
        if not external_order_id:
            return None
        return self.session.scalar(
            select(CheckoutSession).where(CheckoutSession.external_order_id == external_order_id)
        )
