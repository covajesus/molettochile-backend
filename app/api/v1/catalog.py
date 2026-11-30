from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import catalog_service
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("/products")
def list_products(audience: str | None = None, service: CatalogService = Depends(catalog_service)):
    return {"items": service.list_products(audience)}


@router.get("/products/{slug}")
def get_product(slug: str, service: CatalogService = Depends(catalog_service)):
    try:
        return service.get_product(slug)
    except KeyError:
        raise HTTPException(status_code=404, detail="producto no encontrado") from None
