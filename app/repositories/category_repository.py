from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.models import Category, Subcategory


def subcategory_to_dict(item: Subcategory) -> dict:
    return {
        "id": item.id,
        "category_id": item.category_id,
        "slug": item.slug,
        "name": item.name,
        "shop_slug": item.shop_slug or "",
        "sort_order": item.sort_order,
        "active": item.active,
    }


def category_to_dict(item: Category, *, active_subs_only: bool = False) -> dict:
    subs = list(item.subcategories or [])
    if active_subs_only:
        subs = [sub for sub in subs if sub.active]
    return {
        "id": item.id,
        "slug": item.slug,
        "name": item.name,
        "line": item.line or "",
        "image": item.image or "",
        "sort_order": item.sort_order,
        "active": item.active,
        "subcategories": [subcategory_to_dict(sub) for sub in (item.subcategories or [])],
        "groups": [
            {
                "name": sub.name,
                "label": sub.name,
                "slug": sub.slug,
                "shop_slug": sub.shop_slug or "",
                "types": [],
            }
            for sub in subs
        ],
    }


class CategoryRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self, *, active_only: bool = False) -> list[Category]:
        stmt = (
            select(Category)
            .options(selectinload(Category.subcategories))
            .order_by(Category.sort_order.asc(), Category.id.asc())
        )
        if active_only:
            stmt = stmt.where(Category.active.is_(True))
        return list(self.session.scalars(stmt))

    def get(self, category_id: int) -> Category | None:
        return self.session.scalar(
            select(Category)
            .options(selectinload(Category.subcategories))
            .where(Category.id == category_id)
        )

    def get_by_slug(self, slug: str) -> Category | None:
        return self.session.scalar(
            select(Category)
            .options(selectinload(Category.subcategories))
            .where(Category.slug == slug)
        )

    def save(self, category: Category) -> Category:
        self.session.add(category)
        self.session.flush()
        return category

    def delete(self, category: Category) -> None:
        self.session.delete(category)
        self.session.flush()

    def get_sub(self, sub_id: int) -> Subcategory | None:
        return self.session.get(Subcategory, sub_id)

    def save_sub(self, sub: Subcategory) -> Subcategory:
        self.session.add(sub)
        self.session.flush()
        return sub

    def delete_sub(self, sub: Subcategory) -> None:
        self.session.delete(sub)
        self.session.flush()
