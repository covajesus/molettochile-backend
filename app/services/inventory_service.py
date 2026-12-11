class InventoryError(Exception):
    pass


class InventoryService:
    def __init__(self, products) -> None:
        self.products = products

    def list_stock(self, product_id: str) -> list[dict]:
        product = self.products.get(product_id)
        if not product:
            raise KeyError("product not found")
        return [
            {"size": item.size, "color": item.color, "quantity": item.quantity}
            for item in self.products.inventory_of(product_id)
        ]

    def set_quantity(self, product_id: str, size: str, color: str, quantity: int) -> dict:
        if quantity < 0:
            raise InventoryError("quantity cannot be negative")
        variant = self.products.variant(product_id, size, color)
        if not variant:
            raise KeyError("variant not found")
        variant.quantity = quantity
        return {"size": size, "color": color, "quantity": quantity}

    def ensure_available(self, product_id: str, size: str, color: str, qty: int) -> None:
        variant = self.products.variant(product_id, size, color)
        if not variant or variant.quantity < qty:
            raise InventoryError("not enough stock")

    def reserve(self, product_id: str, size: str, color: str, qty: int) -> None:
        variant = self.products.variant(product_id, size, color)
        if not variant or variant.quantity < qty:
            raise InventoryError("not enough stock")
        variant.quantity -= qty

    def release(self, product_id: str, size: str, color: str, qty: int) -> None:
        variant = self.products.variant(product_id, size, color)
        if not variant:
            raise KeyError("variant not found")
        variant.quantity += qty
