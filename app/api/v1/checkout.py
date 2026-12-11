from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field

from app.api.deps import checkout_service
from app.services.checkout_service import CheckoutService
from app.services.payment_gateway_flex import PaymentGatewayFlexClient

router = APIRouter(prefix="/checkout", tags=["checkout"])


class CheckoutCustomer(BaseModel):
    name: str
    email: str
    phone: str


class CheckoutLine(BaseModel):
    productId: str
    name: str
    size: str
    color: str
    qty: int = Field(ge=1)
    price: int = Field(ge=0)


class CheckoutCompleteBody(BaseModel):
    customer: CheckoutCustomer
    address: dict = Field(default_factory=dict)
    items: list[CheckoutLine]
    shipping: int = 0
    reference: str | None = None


@router.post("/complete")
def complete_checkout(
    body: CheckoutCompleteBody,
    service: CheckoutService = Depends(checkout_service),
):
    try:
        return service.complete(body.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/sessions/{reference}")
def checkout_status(
    reference: str,
    reconcile: bool = True,
    service: CheckoutService = Depends(checkout_service),
):
    try:
        return service.get_status(reference, reconcile=reconcile)
    except LookupError:
        raise HTTPException(status_code=404, detail="checkout no encontrado") from None


def _flex_client_from_service(service: CheckoutService) -> PaymentGatewayFlexClient:
    return service._flex_client()


@router.post("/webhooks/confirm")
async def webhook_confirm(
    request: Request,
    service: CheckoutService = Depends(checkout_service),
    apikey: str | None = Header(default=None, alias="Apikey"),
):
    payload = await request.json()
    reference_id = str(payload.get("reference_id") or "")
    order_id = str(payload.get("order_id") or "")
    client = _flex_client_from_service(service)
    if not client.validate_webhook_apikey(apikey or "", reference_id, order_id):
        raise HTTPException(status_code=401, detail="Invalid Apikey")
    try:
        service.mark_paid(reference_id=reference_id, external_order_id=order_id, payload=payload)
    except LookupError:
        raise HTTPException(status_code=404, detail="checkout no encontrado") from None
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"status": "ok"}


@router.post("/webhooks/reject")
async def webhook_reject(
    request: Request,
    service: CheckoutService = Depends(checkout_service),
    apikey: str | None = Header(default=None, alias="Apikey"),
):
    payload = await request.json()
    reference_id = str(payload.get("reference_id") or "")
    order_id = str(payload.get("order_id") or "")
    client = _flex_client_from_service(service)
    if not client.validate_webhook_apikey(apikey or "", reference_id, order_id):
        raise HTTPException(status_code=401, detail="Invalid Apikey")
    try:
        return service.mark_rejected(
            reference_id=reference_id, external_order_id=order_id, payload=payload
        )
    except LookupError:
        raise HTTPException(status_code=404, detail="checkout no encontrado") from None
