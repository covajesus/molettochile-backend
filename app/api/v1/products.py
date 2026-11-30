from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import catalog_service, current_admin
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/admin/products", tags=["admin-products"])


class ProductPatch(BaseModel):
    name: str | None = None
    price: int | None = None
    compareAt: int | None = None
    description: str | None = None
    active: bool | None = None


@router.get("")
def list_admin_products(
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    return {"items": service.list_products()}


@router.patch("/{product_id}")
def patch_product(
    product_id: str,
    body: ProductPatch,
    _: dict = Depends(current_admin),
    service: CatalogService = Depends(catalog_service),
):
    try:
        return service.update_product(product_id, body.model_dump(exclude_unset=True))
    except KeyError:
        raise HTTPException(status_code=404, detail="producto no encontrado") from None
