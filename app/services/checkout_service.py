from __future__ import annotations

import json
import re
from uuid import uuid4

from app.core.config import Settings, settings as app_settings
from app.db.models import CheckoutSession, Order, OrderItem
from app.repositories.checkout_repository import CheckoutRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.settings_repository import SettingsRepository
from app.services.inventory_service import InventoryError, InventoryService
from app.services.payment_gateway_flex import PaymentGatewayFlexClient, PaymentGatewayFlexError
from app.services.settings_service import setting_as_bool

_GATEWAY_PAID = {"completed", "paid", "approved", "success", "confirmed"}
_FLEX_ENABLED_KEY = "payment_gateway_checkout_flex_enabled"
_FLEX_SANDBOX_KEY = "payment_gateway_checkout_flex_sandbox"


def _digits_phone(value: str) -> str:
    digits = re.sub(r"\D+", "", value or "")
    if len(digits) < 6 or len(digits) > 15:
        raise ValueError("Teléfono inválido (Klap requiere 6 a 15 dígitos)")
    return digits


class CheckoutService:
    def __init__(
        self,
        *,
        checkouts: CheckoutRepository,
        orders: OrderRepository,
        inventory: InventoryService,
        products: ProductRepository,
        settings: Settings | None = None,
        settings_repo: SettingsRepository | None = None,
    ) -> None:
        self.checkouts = checkouts
        self.orders = orders
        self.inventory = inventory
        self.products = products
        self.settings = settings or app_settings
        self.settings_repo = settings_repo

    def _db_bool(self, key: str, default: bool) -> bool:
        if self.settings_repo is None:
            return default
        row = self.settings_repo.get(key)
        if not row:
            return default
        return setting_as_bool(row.value, default)

    def _flex_enabled(self) -> bool:
        return self._db_bool(_FLEX_ENABLED_KEY, bool(self.settings.payment_gateway_flex_enabled))

    def _flex_sandbox(self) -> bool:
        return self._db_bool(_FLEX_SANDBOX_KEY, bool(self.settings.payment_gateway_flex_sandbox))

    def _flex_client(self) -> PaymentGatewayFlexClient:
        return PaymentGatewayFlexClient(self.settings, sandbox=self._flex_sandbox())

    def complete(self, payload: dict) -> dict:
        items = payload.get("items") or []
        if not items:
            raise ValueError("empty cart")
        for line in items:
            self.inventory.ensure_available(
                line["productId"], line["size"], line["color"], int(line["qty"])
            )

        reference = (payload.get("reference") or "").strip() or f"MO-{uuid4().hex[:8].upper()}"
        customer = payload.get("customer") or {}
        address = payload.get("address") or {}
        shipping = int(payload.get("shipping") or 0)
        lines = []
        subtotal = 0
        for line in items:
            price = int(line["price"])
            qty = int(line["qty"])
            subtotal += price * qty
            lines.append(
                {
                    "productId": line["productId"],
                    "name": line["name"],
                    "size": line["size"],
                    "color": line["color"],
                    "qty": qty,
                    "price": price,
                    "lineTotal": price * qty,
                }
            )
        total = subtotal + shipping
        phone = _digits_phone(customer.get("phone") or "")

        if not self._flex_enabled() or not self.settings.payment_gateway_flex_api_key:
            return self._complete_simulated(
                reference=reference,
                customer=customer,
                phone=phone,
                address=address,
                lines=lines,
                subtotal=subtotal,
                shipping=shipping,
                total=total,
            )

        session = CheckoutSession(
            reference=reference,
            status="pending",
            customer_email=str(customer.get("email") or "").strip().lower(),
            customer_name=str(customer.get("name") or "").strip(),
            customer_phone=phone,
            address_json=json.dumps(address, ensure_ascii=False),
            lines_json=json.dumps(lines, ensure_ascii=False),
            subtotal=subtotal,
            shipping=shipping,
            total=total,
            payment_provider="checkout_flex",
        )
        self.checkouts.save(session)
        try:
            payment = self._start_gateway(session)
        except PaymentGatewayFlexError as exc:
            session.status = "rejected"
            session.provider_payload = json.dumps({"error": str(exc)}, ensure_ascii=False)
            self.checkouts.save(session)
            raise ValueError(str(exc)) from exc
        return {
            "reference": session.reference,
            "status": "pending",
            "total": session.total,
            "orderId": None,
            "checkoutSessionId": session.id,
            "paymentSession": payment,
        }

    def _complete_simulated(self, **kwargs) -> dict:
        order = self._create_order_from_lines(
            reference=kwargs["reference"],
            customer=kwargs["customer"],
            phone=kwargs["phone"],
            address=kwargs["address"],
            lines=kwargs["lines"],
            subtotal=kwargs["subtotal"],
            shipping=kwargs["shipping"],
            total=kwargs["total"],
            status="paid",
            payment_provider="simulated",
            reserve=True,
        )
        return {
            "reference": order.reference,
            "status": "paid",
            "total": order.total,
            "orderId": order.id,
            "checkoutSessionId": None,
            "paymentSession": None,
        }

    def _start_gateway(self, session: CheckoutSession) -> dict:
        client = self._flex_client()
        sandbox = self._flex_sandbox()
        name_parts = session.customer_name.split(None, 1)
        first_name = name_parts[0] if name_parts else "Cliente"
        last_name = name_parts[1] if len(name_parts) > 1 else "-"
        methods = [
            part.strip()
            for part in self.settings.payment_gateway_flex_methods.split(",")
            if part.strip()
        ] or ["tarjetas"]
        api_base = self.settings.public_api_base_url.rstrip("/")
        storefront = self.settings.storefront_base_url.rstrip("/")
        lines = json.loads(session.lines_json or "[]")
        body = {
            "reference_id": session.reference,
            "user": {
                "email": session.customer_email,
                "first_name": first_name,
                "last_name": last_name,
                "phone": session.customer_phone,
                "country": "CL",
            },
            "amount": {
                "currency": "CLP",
                "total": max(50, int(session.total)),
                "details": {"subtotal": max(0, int(session.subtotal)), "tax": 0},
            },
            "methods": methods,
            "items": [
                {
                    "name": str(line.get("name") or "Producto")[:120],
                    "code": str(line.get("productId") or "SKU")[:64],
                    "price": int(line.get("lineTotal") or 0),
                    "unit_price": int(line.get("price") or 0),
                    "quantity": int(line.get("qty") or 1),
                }
                for line in lines
            ],
            "description": f"Compra {session.reference}",
            "customs": [
                {"key": "tarjetas_expiration_minutes", "value": "30"},
                {"key": "notify_payment_user", "value": "false"},
            ],
            "urls": {
                "return_url": f"{storefront}/checkout?payment=return&ref={session.reference}",
                "cancel_url": f"{storefront}/checkout?payment=cancel&ref={session.reference}",
            },
            "webhooks": {
                "webhook_confirm": f"{api_base}/checkout/webhooks/confirm",
                "webhook_reject": f"{api_base}/checkout/webhooks/reject",
            },
        }
        provider = client.create_order(body, idempotency_key=str(uuid4()))
        session.external_order_id = str(provider.get("order_id") or "")
        session.redirect_url = str(provider.get("redirect_url") or "")
        session.provider_payload = json.dumps(provider, ensure_ascii=False)
        self.checkouts.save(session)
        return {
            "provider": "checkout_flex",
            "sandbox": sandbox,
            "orderId": session.external_order_id,
            "redirectUrl": session.redirect_url,
            "scriptUrl": client.script_url,
        }

    def get_status(self, reference: str, *, reconcile: bool = False) -> dict:
        if reconcile:
            self.reconcile_reference(reference)
        order = self.orders.get_by_reference(reference)
        if order:
            return {
                "reference": order.reference,
                "status": order.status,
                "total": order.total,
                "orderId": order.id,
                "paymentPending": False,
            }
        session = self.checkouts.get_by_reference(reference)
        if session:
            return {
                "reference": session.reference,
                "status": session.status,
                "total": session.total,
                "orderId": session.order_id,
                "checkoutSessionId": session.id,
                "paymentPending": session.status == "pending",
                "paymentSession": {
                    "orderId": session.external_order_id,
                    "scriptUrl": self._flex_client().script_url,
                    "redirectUrl": session.redirect_url,
                    "sandbox": self._flex_sandbox(),
                    "provider": "checkout_flex",
                }
                if session.status == "pending" and session.external_order_id
                else None,
            }
        raise LookupError("Checkout not found")

    def mark_paid(self, *, reference_id: str, external_order_id: str, payload: dict) -> Order:
        existing = self.orders.get_by_reference(reference_id)
        if existing and existing.status == "paid":
            return existing
        session = self.checkouts.get_by_reference(reference_id) or self.checkouts.get_by_external_id(
            external_order_id
        )
        if not session:
            raise LookupError("Checkout session not found")
        if session.status == "completed" and session.order_id:
            order = self.orders.get(session.order_id)
            if order:
                return order
        lines = json.loads(session.lines_json or "[]")
        address = json.loads(session.address_json or "{}")
        order = self._create_order_from_lines(
            reference=session.reference,
            customer={"name": session.customer_name, "email": session.customer_email},
            phone=session.customer_phone,
            address=address,
            lines=lines,
            subtotal=session.subtotal,
            shipping=session.shipping,
            total=session.total,
            status="paid",
            payment_provider="checkout_flex",
            external_order_id=external_order_id or session.external_order_id,
            provider_payload={"confirm": payload},
            reserve=True,
        )
        session.status = "completed"
        session.order_id = order.id
        session.external_order_id = external_order_id or session.external_order_id
        session.provider_payload = json.dumps(
            {**(json.loads(session.provider_payload or "{}")), "confirm": payload},
            ensure_ascii=False,
        )
        self.checkouts.save(session)
        return order

    def mark_rejected(self, *, reference_id: str, external_order_id: str, payload: dict) -> dict:
        session = self.checkouts.get_by_reference(reference_id) or self.checkouts.get_by_external_id(
            external_order_id
        )
        if not session:
            raise LookupError("Checkout session not found")
        session.status = "rejected"
        session.provider_payload = json.dumps(
            {**(json.loads(session.provider_payload or "{}")), "reject": payload},
            ensure_ascii=False,
        )
        self.checkouts.save(session)
        return {"reference": session.reference, "status": "rejected"}

    def reconcile_reference(self, reference: str) -> None:
        session = self.checkouts.get_by_reference(reference)
        if not session or session.status != "pending" or not session.external_order_id:
            return
        client = self._flex_client()
        try:
            data = client.get_order(session.external_order_id)
        except PaymentGatewayFlexError:
            return
        status = str(data.get("status") or "").lower()
        if status in _GATEWAY_PAID:
            self.mark_paid(
                reference_id=session.reference,
                external_order_id=session.external_order_id,
                payload=data,
            )
        elif status in {"rejected", "cancelled", "canceled", "failed"}:
            self.mark_rejected(
                reference_id=session.reference,
                external_order_id=session.external_order_id,
                payload=data,
            )

    def _create_order_from_lines(
        self,
        *,
        reference: str,
        customer: dict,
        phone: str,
        address: dict,
        lines: list[dict],
        subtotal: int,
        shipping: int,
        total: int,
        status: str,
        payment_provider: str,
        external_order_id: str = "",
        provider_payload: dict | None = None,
        reserve: bool = False,
    ) -> Order:
        if reserve:
            for line in lines:
                try:
                    self.inventory.reserve(
                        line["productId"], line["size"], line["color"], int(line["qty"])
                    )
                except InventoryError as exc:
                    raise ValueError(str(exc)) from exc
        order = Order(
            reference=reference,
            channel="web",
            status=status,
            customer_email=str(customer.get("email") or "").strip().lower(),
            customer_name=str(customer.get("name") or "").strip(),
            customer_phone=phone,
            address_json=json.dumps(address, ensure_ascii=False),
            subtotal=subtotal,
            shipping=shipping,
            total=total,
            payment_provider=payment_provider,
            external_order_id=external_order_id,
            provider_payload=json.dumps(provider_payload or {}, ensure_ascii=False),
        )
        for line in lines:
            order.items.append(
                OrderItem(
                    product_id=line["productId"],
                    name=line["name"],
                    size=line["size"],
                    color=line["color"],
                    qty=int(line["qty"]),
                    price=int(line["price"]),
                )
            )
        self.orders.save(order)
        return order
