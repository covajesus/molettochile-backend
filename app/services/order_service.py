from app.db.models import Order, OrderItem
from app.repositories.order_repository import OrderRepository
from app.services.inventory_service import InventoryService


class OrderService:
    def __init__(self, orders: OrderRepository, inventory: InventoryService) -> None:
        self.orders = orders
        self.inventory = inventory

    def list_orders(self) -> list[dict]:
        return [self._to_dict(order) for order in self.orders.list_all()]

    def place(self, payload: dict) -> dict:
        items = payload.get("items") or []
        if not items:
            raise ValueError("empty cart")
        order = Order(
            channel=payload.get("channel") or "web",
            status="created",
            customer_email=payload["email"],
            customer_name=payload["name"],
            total=0,
        )
        total = 0
        for line in items:
            self.inventory.reserve(line["productId"], line["size"], line["color"], line["qty"])
            price = int(line["price"])
            total += price * int(line["qty"])
            order.items.append(
                OrderItem(
                    product_id=line["productId"],
                    name=line["name"],
                    size=line["size"],
                    color=line["color"],
                    qty=line["qty"],
                    price=price,
                )
            )
        order.total = total
        self.orders.save(order)
        return self._to_dict(order)

    def _to_dict(self, order: Order) -> dict:
        return {
            "id": order.id,
            "reference": getattr(order, "reference", "") or "",
            "channel": order.channel,
            "status": order.status,
            "email": order.customer_email,
            "name": order.customer_name,
            "phone": getattr(order, "customer_phone", "") or "",
            "subtotal": getattr(order, "subtotal", 0) or 0,
            "shipping": getattr(order, "shipping", 0) or 0,
            "total": order.total,
            "paymentProvider": getattr(order, "payment_provider", "") or "",
            "externalOrderId": getattr(order, "external_order_id", "") or "",
            "createdAt": order.created_at.isoformat() if order.created_at else None,
            "items": [
                {
                    "productId": item.product_id,
                    "name": item.name,
                    "size": item.size,
                    "color": item.color,
                    "qty": item.qty,
                    "price": item.price,
                }
                for item in order.items
            ],
        }
