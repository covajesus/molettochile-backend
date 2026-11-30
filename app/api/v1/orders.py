from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.deps import current_admin, order_service
from app.services.inventory_service import InventoryError
from app.services.order_service import OrderService

router = APIRouter(tags=["orders"])


class OrderLine(BaseModel):
    productId: str
    name: str
    size: str
    color: str
    qty: int
    price: int


class PlaceOrderBody(BaseModel):
    name: str
    email: str
    channel: str = "web"
    items: list[OrderLine]


@router.post("/orders")
def place_order(body: PlaceOrderBody, service: OrderService = Depends(order_service)):
    try:
        return service.place(body.model_dump())
    except InventoryError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from None


@router.get("/admin/orders")
def list_orders(
    _: dict = Depends(current_admin),
    service: OrderService = Depends(order_service),
):
    return {"items": service.list_orders()}
