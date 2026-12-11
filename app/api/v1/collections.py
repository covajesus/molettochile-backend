from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import collection_service, current_admin
from app.services.collection_service import CollectionService

router = APIRouter(tags=["collections"])


class CollectionBody(BaseModel):
    slug: str | None = None
    name: str | None = None
    kind: str | None = None
    headline: str | None = None
    concept: str | None = None
    line: str | None = None
    image: str | None = None
    sort_order: int | None = None
    active: bool | None = None


@router.get("/catalog/collections")
def list_public_collections(
    kind: str | None = None,
    service: CollectionService = Depends(collection_service),
):
    return {"items": service.list_public(kind)}


@router.get("/admin/collections")
def list_admin_collections(
    _: dict = Depends(current_admin),
    service: CollectionService = Depends(collection_service),
):
    return {"items": service.list_admin()}


@router.post("/admin/collections")
def create_collection(
    body: CollectionBody,
    _: dict = Depends(current_admin),
    service: CollectionService = Depends(collection_service),
):
    try:
        return service.create(body.model_dump(exclude_unset=True))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/admin/collections/{collection_id}")
def patch_collection(
    collection_id: int,
    body: CollectionBody,
    _: dict = Depends(current_admin),
    service: CollectionService = Depends(collection_service),
):
    try:
        return service.update(collection_id, body.model_dump(exclude_unset=True))
    except KeyError:
        raise HTTPException(status_code=404, detail="colección no encontrada") from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/admin/collections/{collection_id}")
def delete_collection(
    collection_id: int,
    _: dict = Depends(current_admin),
    service: CollectionService = Depends(collection_service),
):
    try:
        return service.delete(collection_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="colección no encontrada") from None
