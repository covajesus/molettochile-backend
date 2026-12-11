from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import catalog_service, current_admin
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/admin/products", tags=["admin-products"])


class ProductBody(BaseModel):
    id: str | None = None
    slug: str | None = None
    name: str | None = None
    audience: str | None = None
    group: str | None = None
    type: str | None = None
    kind: str | None = None
    line: str | None = None
    price: int | None = None
    compareAt: int | None = None
    lead: bool | None = None
    featured: bool | None = None
    colors: list[str] | None = None
    sizes: list[str] | None = None
    image: str | None = None
    photos: dict | list | None = None
    composition: str | None = None
    description: str | None = None
    care: str | None = None
    active: bool | None = None


@router.get("")
def list_admin_products(
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    return {"items": service.list_products(include_inactive=True)}


@router.post("")
def create_product(
    body: ProductBody,
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    try:
        return service.create_product(body.model_dump(exclude_unset=True))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{product_id}")
def get_admin_product(
    product_id: str,
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    try:
        return service.get_product_by_id(product_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="producto no encontrado") from None


@router.patch("/{product_id}")
def patch_product(
    product_id: str,
    body: ProductBody,
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    try:
        return service.update_product(product_id, body.model_dump(exclude_unset=True))
    except KeyError:
        raise HTTPException(status_code=404, detail="producto no encontrado") from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.put("/{product_id}")
def put_product(
    product_id: str,
    body: ProductBody,
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    return patch_product(product_id, body, _, service)


@router.delete("/{product_id}")
def delete_product(
    product_id: str,
    hard: bool = False,
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    try:
        return service.delete_product(product_id, hard=hard)
    except KeyError:
        raise HTTPException(status_code=404, detail="producto no encontrado") from None
