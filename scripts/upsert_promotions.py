"""Upsert promotions setting into seed JSON, local DB, and production API."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PROMOTIONS = {
    "title": "Bases Legales de Promociones y Campañas Comerciales",
    "lede": "Plantilla marco homologada según Ley N° 19.496 (Art. 35 y 36) para moletto.cl",
    "sections": [
        {
            "title": "1. Organizador y Alcance",
            "paragraphs": [
                "Las presentes Bases Legales regulan las promociones, descuentos, cupones y campañas comerciales ofrecidas por [Razón Social de la Empresa] ('Moletto'), RUT [XX.XXX.XXX-X], exclusivamente para compras realizadas a través de www.moletto.cl dentro del territorio continental de Chile, salvo que en una campaña específica se indique la inclusión de tiendas físicas.",
            ],
        },
        {
            "title": "2. Vigencia y Stock Disponible",
            "paragraphs": [
                "Plazo de duración: Cada campaña o código promocional tendrá una fecha y hora de inicio y término claramente informada en la pieza gráfica, banner o correo respectivo.",
                "Limitación de stock: Todas las promociones son válidas hasta la fecha de término indicada o hasta agotar el stock asignado a la campaña (lo que ocurra primero). Una vez agotado el stock promocional, el producto volverá a su precio normal de referencia.",
                "Precios anteriores: En cumplimiento de la Ley N° 19.496, cuando se informe un porcentaje de descuento, este se calculará sobre el precio efectivamente cobrado por Moletto durante los 30 días anteriores al inicio de la oferta.",
            ],
        },
        {
            "title": "3. Condiciones de Uso de Cupones y Descuentos",
            "paragraphs": [
                "Aplicación: Los códigos promocionales deben ingresarse en el campo habilitado durante el proceso de checkout antes de finalizar el pago. No es posible aplicar descuentos de forma retroactiva a compras ya confirmadas.",
                "No acumulables: Salvo indicación expresa en contrario, los cupones y descuentos no son acumulables entre sí, ni aplican sobre productos en liquidación, packs con precio rebajado o costos de despacho.",
                "Un solo uso: Cada código de descuento puede utilizarse una sola vez por compra (un cupón por pedido) y no es canjeable por dinero en efectivo.",
            ],
        },
        {
            "title": "4. Promociones de Regalo por Compra o '2x1 / 3x2'",
            "paragraphs": [
                "En campañas que incluyan la entrega gratuita o rebajada de un producto por la compra de otro, el artículo promocional se despachará en el mismo envío del pedido principal. En caso de ejercer el Derecho a Retracto o solicitar la devolución del dinero por el pedido completo, el cliente deberá restituir también el producto entregado gratuitamente en perfecto estado y sin uso.",
            ],
        },
        {
            "title": "5. Cambios, Devoluciones y Garantía en Productos en Oferta",
            "paragraphs": [
                "Los productos adquiridos con descuento mantienen íntegramente su Garantía Legal de 6 meses por fallas de fabricación. En caso de solicitar un cambio voluntario de talla o color (sujeto a disponibilidad de stock y exclusiones de higiene en ropa interior, pantys y calcetines abiertos), se respetará el valor efectivamente pagado en la boleta. Si el cliente desea cambiarlo por un producto distinto fuera de promoción, deberá pagar la diferencia de precio vigente.",
            ],
        },
    ],
}


def update_seed_file() -> None:
    path = ROOT / "seed" / "settings.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["promotions"] = PROMOTIONS
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("seed/settings.json OK")


def upsert_local_db() -> None:
    from app.db.seed import seed_settings
    from app.db.session import SessionLocal

    session = SessionLocal()
    try:
        seed_settings(session, upsert=True)
        print("local DB settings upsert OK")
    finally:
        session.close()


def http_json(method: str, url: str, payload: dict | None = None, token: str | None = None) -> dict:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def upsert_production() -> None:
    base = "https://api.molettochile.cl/api/v1"
    login = http_json(
        "POST",
        f"{base}/auth/login",
        {"email": "admin@moletto.cl", "password": "moletto123"},
    )
    token = login.get("access_token") or login.get("token")
    if not token:
        raise RuntimeError(f"login sin token: {login}")
    updated = http_json(
        "PUT",
        f"{base}/admin/settings/promotions",
        {
            "title": PROMOTIONS["title"],
            "lede": PROMOTIONS["lede"],
            "sections": PROMOTIONS["sections"],
        },
        token=token,
    )
    print(
        "production API promotions OK:",
        updated.get("title"),
        "sections=",
        len(updated.get("sections") or []),
    )


if __name__ == "__main__":
    update_seed_file()
    try:
        upsert_local_db()
    except Exception as exc:
        print("local DB skip:", exc)
    try:
        upsert_production()
    except Exception as exc:
        print("production API skip:", exc)
        raise
