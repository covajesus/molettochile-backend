import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import InventoryItem, Product


class ProductRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_active(self, audience: str | None = None) -> list[Product]:
        stmt = select(Product).where(Product.active.is_(True))
        if audience:
            stmt = stmt.where(Product.audience == audience)
        return list(self.session.scalars(stmt))

    def get_by_slug(self, slug: str) -> Product | None:
        return self.session.scalar(select(Product).where(Product.slug == slug))

    def get(self, product_id: str) -> Product | None:
        return self.session.get(Product, product_id)

    def save(self, product: Product) -> Product:
        self.session.add(product)
        self.session.flush()
        return product

    def inventory_of(self, product_id: str) -> list[InventoryItem]:
        return list(
            self.session.scalars(select(InventoryItem).where(InventoryItem.product_id == product_id))
        )

    def variant(self, product_id: str, size: str, color: str) -> InventoryItem | None:
        return self.session.scalar(
            select(InventoryItem).where(
                InventoryItem.product_id == product_id,
                InventoryItem.size == size,
                InventoryItem.color == color,
            )
        )


def product_to_dict(product: Product, inventory: list[InventoryItem] | None = None) -> dict:
    return {
        "id": product.id,
        "slug": product.slug,
        "name": product.name,
        "audience": product.audience,
        "group": product.group_name,
        "type": product.type_name,
        "kind": product.kind,
        "line": product.line,
        "price": product.price,
        "compareAt": product.compare_at,
        "lead": product.lead,
        "featured": product.featured,
        "colors": json.loads(product.colors),
        "sizes": json.loads(product.sizes),
        "image": product.image,
        "photos": json.loads(product.photos) if product.photos else None,
        "composition": product.composition,
        "description": product.description,
        "care": product.care,
        "active": product.active,
        "stock": sum(item.quantity for item in (inventory or [])),
        "inventory": [
            {"size": item.size, "color": item.color, "quantity": item.quantity}
            for item in (inventory or [])
        ],
    }
