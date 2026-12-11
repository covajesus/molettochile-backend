import json

from app.db.models import Product
from app.repositories.product_repository import ProductRepository, new_product_id, product_to_dict


class CatalogService:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def list_products(self, audience: str | None = None, *, include_inactive: bool = False) -> list[dict]:
        rows = self.products.list_all() if include_inactive else self.products.list_active(audience)
        if include_inactive and audience:
            rows = [item for item in rows if item.audience == audience]
        return [product_to_dict(item, self.products.inventory_of(item.id)) for item in rows]

    def get_product(self, slug: str) -> dict:
        product = self.products.get_by_slug(slug)
        if not product or not product.active:
            raise KeyError("product not found")
        return product_to_dict(product, self.products.inventory_of(product.id))

    def get_product_by_id(self, product_id: str) -> dict:
        product = self.products.get(product_id)
        if not product:
            raise KeyError("product not found")
        return product_to_dict(product, self.products.inventory_of(product.id))

    def create_product(self, data: dict) -> dict:
        product_id = (data.get("id") or "").strip() or new_product_id()
        if self.products.get(product_id):
            raise ValueError("product id already exists")
        slug = (data.get("slug") or "").strip()
        if not slug:
            raise ValueError("slug required")
        if self.products.get_by_slug(slug):
            raise ValueError("slug already exists")
        colors = data.get("colors") or []
        sizes = data.get("sizes") or []
        product = Product(
            id=product_id,
            slug=slug,
            name=(data.get("name") or "").strip() or "Producto",
            audience=(data.get("audience") or "women").strip(),
            group_name=(data.get("group") or "Calcetines").strip(),
            type_name=(data.get("type") or "Básicos").strip(),
            kind=(data.get("kind") or "sock").strip(),
            line=(data.get("line") or "esenciales").strip(),
            price=int(data.get("price") or 0),
            compare_at=data.get("compareAt"),
            lead=bool(data.get("lead")),
            featured=bool(data.get("featured")),
            colors=json.dumps(colors, ensure_ascii=False),
            sizes=json.dumps(sizes, ensure_ascii=False),
            image=data.get("image") or "",
            photos=json.dumps(data["photos"], ensure_ascii=False) if data.get("photos") else None,
            composition=data.get("composition") or "",
            description=data.get("description") or "",
            care=data.get("care") or "",
            active=bool(data.get("active", True)),
        )
        self.products.save(product)
        self.products.ensure_inventory(product.id, colors, sizes)
        return product_to_dict(product, self.products.inventory_of(product.id))

    def update_product(self, product_id: str, data: dict) -> dict:
        product = self.products.get(product_id)
        if not product:
            raise KeyError("product not found")
        mapping = {
            "name": "name",
            "slug": "slug",
            "audience": "audience",
            "group": "group_name",
            "type": "type_name",
            "kind": "kind",
            "line": "line",
            "price": "price",
            "description": "description",
            "composition": "composition",
            "care": "care",
            "image": "image",
            "active": "active",
            "lead": "lead",
            "featured": "featured",
        }
        for src, dest in mapping.items():
            if src in data and data[src] is not None:
                value = data[src]
                if src == "price":
                    value = int(value)
                setattr(product, dest, value)
        if "compareAt" in data:
            product.compare_at = data["compareAt"]
        if "colors" in data and data["colors"] is not None:
            product.colors = json.dumps(data["colors"], ensure_ascii=False)
        if "sizes" in data and data["sizes"] is not None:
            product.sizes = json.dumps(data["sizes"], ensure_ascii=False)
        if "photos" in data:
            product.photos = (
                json.dumps(data["photos"], ensure_ascii=False) if data["photos"] else None
            )
        if "slug" in data and data["slug"]:
            other = self.products.get_by_slug(str(data["slug"]).strip())
            if other and other.id != product.id:
                raise ValueError("slug already exists")
        self.products.save(product)
        colors = json.loads(product.colors or "[]")
        sizes = json.loads(product.sizes or "[]")
        self.products.ensure_inventory(product.id, colors, sizes)
        return product_to_dict(product, self.products.inventory_of(product.id))

    def delete_product(self, product_id: str, *, hard: bool = False) -> dict:
        product = self.products.get(product_id)
        if not product:
            raise KeyError("product not found")
        if hard:
            self.products.delete(product)
            return {"ok": True, "id": product_id, "hard": True}
        product.active = False
        self.products.save(product)
        return product_to_dict(product, self.products.inventory_of(product.id))
