from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Collection


def collection_to_dict(item: Collection) -> dict:
    return {
        "id": item.id,
        "slug": item.slug,
        "name": item.name,
        "kind": item.kind or "collection",
        "headline": item.headline or "",
        "concept": item.concept or "",
        "line": item.line or "",
        "image": item.image or "",
        "sort_order": item.sort_order,
        "active": item.active,
    }


class CollectionRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self, *, active_only: bool = False, kind: str | None = None) -> list[Collection]:
        stmt = select(Collection).order_by(Collection.sort_order.asc(), Collection.id.asc())
        if active_only:
            stmt = stmt.where(Collection.active.is_(True))
        if kind:
            stmt = stmt.where(Collection.kind == kind)
        return list(self.session.scalars(stmt))

    def get(self, collection_id: int) -> Collection | None:
        return self.session.get(Collection, collection_id)

    def get_by_slug(self, slug: str) -> Collection | None:
        return self.session.scalar(select(Collection).where(Collection.slug == slug))

    def save(self, item: Collection) -> Collection:
        self.session.add(item)
        self.session.flush()
        return item

    def delete(self, item: Collection) -> None:
        self.session.delete(item)
        self.session.flush()
