from app.repositories.product_repository import ProductRepository, product_to_dict


class CatalogService:
    def __init__(self, products: ProductRepository) -> None:
        self.products = products

    def list_products(self, audience: str | None = None) -> list[dict]:
        return [
            product_to_dict(item, self.products.inventory_of(item.id))
            for item in self.products.list_active(audience)
        ]

    def get_product(self, slug: str) -> dict:
        product = self.products.get_by_slug(slug)
        if not product or not product.active:
            raise KeyError("product not found")
        return product_to_dict(product, self.products.inventory_of(product.id))

    def update_product(self, product_id: str, data: dict) -> dict:
        product = self.products.get(product_id)
        if not product:
            raise KeyError("product not found")
        for field in ("name", "price", "description", "active"):
            if field in data and data[field] is not None:
                setattr(product, field, data[field])
        if "compareAt" in data:
            product.compare_at = data["compareAt"]
        self.products.save(product)
        return product_to_dict(product, self.products.inventory_of(product.id))
