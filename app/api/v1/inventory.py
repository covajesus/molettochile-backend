from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import current_admin, inventory_service
from app.services.inventory_service import InventoryError, InventoryService

router = APIRouter(prefix="/admin/inventory", tags=["admin-inventory"])


class StockBody(BaseModel):
    size: str
    color: str
    quantity: int


@router.get("/{product_id}")
def list_stock(
    product_id: str,
    _: dict = Depends(current_admin),
    service: InventoryService = Depends(inventory_service),
):
    try:
        return {"items": service.list_stock(product_id)}
    except KeyError:
        raise HTTPException(status_code=404, detail="producto no encontrado") from None


@router.put("/{product_id}")
def set_stock(
    product_id: str,
    body: StockBody,
    _: dict = Depends(current_admin),
    service: InventoryService = Depends(inventory_service),
):
    try:
        return service.set_quantity(product_id, body.size, body.color, body.quantity)
    except InventoryError as error:
        raise HTTPException(status_code=400, detail=str(error)) from None
    except KeyError:
        raise HTTPException(status_code=404, detail="variante no encontrada") from None
