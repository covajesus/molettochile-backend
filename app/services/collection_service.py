from app.db.models import Collection
from app.repositories.collection_repository import CollectionRepository, collection_to_dict


class CollectionService:
    def __init__(self, collections: CollectionRepository) -> None:
        self.collections = collections

    def list_public(self, kind: str | None = None) -> list[dict]:
        return [
            collection_to_dict(item)
            for item in self.collections.list_all(active_only=True, kind=kind)
        ]

    def list_admin(self) -> list[dict]:
        return [collection_to_dict(item) for item in self.collections.list_all()]

    def create(self, data: dict) -> dict:
        slug = (data.get("slug") or "").strip()
        if not slug:
            raise ValueError("slug required")
        if self.collections.get_by_slug(slug):
            raise ValueError("slug already exists")
        item = Collection(
            slug=slug,
            name=(data.get("name") or "").strip() or slug,
            kind=(data.get("kind") or "collection").strip() or "collection",
            headline=(data.get("headline") or "").strip(),
            concept=(data.get("concept") or "").strip(),
            line=(data.get("line") or "").strip(),
            image=(data.get("image") or "").strip(),
            sort_order=int(data.get("sort_order") or 0),
            active=bool(data.get("active", True)),
        )
        self.collections.save(item)
        return collection_to_dict(item)

    def update(self, collection_id: int, data: dict) -> dict:
        item = self.collections.get(collection_id)
        if not item:
            raise KeyError("collection not found")
        if "slug" in data and data["slug"] is not None:
            slug = str(data["slug"]).strip()
            other = self.collections.get_by_slug(slug)
            if other and other.id != item.id:
                raise ValueError("slug already exists")
            item.slug = slug
        for field in ("name", "kind", "headline", "concept", "line", "image"):
            if field in data and data[field] is not None:
                setattr(item, field, str(data[field]).strip())
        if "sort_order" in data and data["sort_order"] is not None:
            item.sort_order = int(data["sort_order"])
        if "active" in data and data["active"] is not None:
            item.active = bool(data["active"])
        self.collections.save(item)
        return collection_to_dict(item)

    def delete(self, collection_id: int) -> dict:
        item = self.collections.get(collection_id)
        if not item:
            raise KeyError("collection not found")
        self.collections.delete(item)
        return {"ok": True, "id": collection_id}
