from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Order


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[Order]:
        return list(self.session.scalars(select(Order).order_by(Order.id.desc())))

    def get(self, order_id: int) -> Order | None:
        return self.session.get(Order, order_id)

    def get_by_reference(self, reference: str) -> Order | None:
        if not reference:
            return None
        return self.session.scalar(select(Order).where(Order.reference == reference))

    def save(self, order: Order) -> Order:
        self.session.add(order)
        self.session.flush()
        return order
