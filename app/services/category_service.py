from app.db.models import Category, Subcategory
from app.repositories.category_repository import (
    CategoryRepository,
    category_to_dict,
    subcategory_to_dict,
)


class CategoryService:
    def __init__(self, categories: CategoryRepository) -> None:
        self.categories = categories

    def list_public(self) -> list[dict]:
        return [
            category_to_dict(category, active_subs_only=True)
            for category in self.categories.list_all(active_only=True)
        ]

    def list_admin(self) -> list[dict]:
        return [category_to_dict(item) for item in self.categories.list_all()]

    def create_category(self, data: dict) -> dict:
        slug = (data.get("slug") or "").strip()
        if not slug:
            raise ValueError("slug required")
        if self.categories.get_by_slug(slug):
            raise ValueError("slug already exists")
        category = Category(
            slug=slug,
            name=(data.get("name") or "").strip() or slug,
            line=(data.get("line") or "").strip(),
            image=(data.get("image") or "").strip(),
            sort_order=int(data.get("sort_order") or 0),
            active=bool(data.get("active", True)),
        )
        self.categories.save(category)
        return category_to_dict(self.categories.get(category.id))

    def update_category(self, category_id: int, data: dict) -> dict:
        category = self.categories.get(category_id)
        if not category:
            raise KeyError("category not found")
        if "slug" in data and data["slug"] is not None:
            slug = str(data["slug"]).strip()
            other = self.categories.get_by_slug(slug)
            if other and other.id != category.id:
                raise ValueError("slug already exists")
            category.slug = slug
        for field in ("name", "line", "image"):
            if field in data and data[field] is not None:
                setattr(category, field, str(data[field]).strip())
        if "sort_order" in data and data["sort_order"] is not None:
            category.sort_order = int(data["sort_order"])
        if "active" in data and data["active"] is not None:
            category.active = bool(data["active"])
        self.categories.save(category)
        return category_to_dict(self.categories.get(category.id))

    def delete_category(self, category_id: int) -> dict:
        category = self.categories.get(category_id)
        if not category:
            raise KeyError("category not found")
        self.categories.delete(category)
        return {"ok": True, "id": category_id}

    def create_subcategory(self, category_id: int, data: dict) -> dict:
        category = self.categories.get(category_id)
        if not category:
            raise KeyError("category not found")
        slug = (data.get("slug") or "").strip()
        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name required")
        if not slug:
            slug = name.lower().replace(" ", "-")
        sub = Subcategory(
            category_id=category_id,
            slug=slug,
            name=name,
            shop_slug=(data.get("shop_slug") or "").strip(),
            sort_order=int(data.get("sort_order") or 0),
            active=bool(data.get("active", True)),
        )
        self.categories.save_sub(sub)
        return subcategory_to_dict(sub)

    def update_subcategory(self, sub_id: int, data: dict) -> dict:
        sub = self.categories.get_sub(sub_id)
        if not sub:
            raise KeyError("subcategory not found")
        for field in ("slug", "name", "shop_slug"):
            if field in data and data[field] is not None:
                setattr(sub, field, str(data[field]).strip())
        if "sort_order" in data and data["sort_order"] is not None:
            sub.sort_order = int(data["sort_order"])
        if "active" in data and data["active"] is not None:
            sub.active = bool(data["active"])
        if "category_id" in data and data["category_id"] is not None:
            sub.category_id = int(data["category_id"])
        self.categories.save_sub(sub)
        return subcategory_to_dict(sub)

    def delete_subcategory(self, sub_id: int) -> dict:
        sub = self.categories.get_sub(sub_id)
        if not sub:
            raise KeyError("subcategory not found")
        self.categories.delete_sub(sub)
        return {"ok": True, "id": sub_id}
