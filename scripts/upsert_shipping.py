"""Upsert shipping setting into seed JSON, local DB, and production API."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SHIPPING = {
    "title": "Política de Despachos y Entregas",
    "lede": "Condiciones de envío, cobertura, plazos y retiro | moletto.cl",
    "sections": [
        {
            "title": "1. Cobertura de Envíos",
            "paragraphs": [
                "Moletto realiza despachos a domicilio a todo el territorio continental de Chile a través de operadores logísticos certificados. Quedan excluidas de cobertura directa o despacho gratuito las zonas extremas y territorios insulares de difícil acceso (como Isla de Pascua, Archipiélago Juan Fernández y Antártica Chilena), lo cual será informado claramente en el carrito antes de efectuar el pago.",
            ],
        },
        {
            "title": "2. Plazos Estimados de Entrega y Modalidades",
            "paragraphs": [
                "Los plazos de entrega se cuentan en días hábiles (lunes a viernes, excluyendo festivos) desde la confirmación del pago:",
                "Despacho a domicilio Región Metropolitana: [2 a 3] días hábiles.",
                "Despacho a domicilio Regiones: [3 a 5] días hábiles (pudiendo extenderse hasta [7] días hábiles en zonas extremas del norte o sur).",
                "Retiro en tienda / puntos habilitados (si aplica): [2 a 5] días hábiles según disponibilidad de sucursal.",
                "Nota: Durante eventos masivos de comercio electrónico (CyberDay, Black Friday, Navidad o campañas especiales), los tiempos de entrega pueden experimentar demoras adicionales, las cuales serán informadas previamente en el proceso de compra.",
            ],
        },
        {
            "title": "3. Costos de Despacho y Envío Gratis",
            "paragraphs": [
                "El valor del despacho se calcula automáticamente en el checkout según la comuna de destino y el peso/volumen del pedido, informándose antes del pago. En caso de existir campañas de 'Despacho Gratis' por compras sobre un monto determinado, este beneficio aplicará exclusivamente dentro de Chile continental y bajo las condiciones vigentes de la promoción.",
            ],
        },
        {
            "title": "4. Seguimiento y Recepción del Pedido",
            "paragraphs": [
                "Seguimiento en línea: Una vez que tu pedido sea despachado desde nuestra bodega, recibirás un correo electrónico con el número de seguimiento (tracking) para revisar el estado de tu envío.",
                "Responsabilidad de datos: Es responsabilidad exclusiva del cliente ingresar correctamente la dirección, numeración, departamento/oficina, comuna y teléfono de contacto.",
                "Intentos de entrega: El operador logístico realizará hasta [2] intentos de entrega en el domicilio indicado. Si no es posible concretar la entrega por ausencia o error en la dirección, el paquete retornará a nuestra bodega y Servicio al Cliente te contactará para coordinar un nuevo envío (sujeto a pago de nuevo despacho) o la anulación y reembolso del valor de los productos.",
            ],
        },
    ],
}


def update_seed_file() -> None:
    path = ROOT / "seed" / "settings.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["shipping"] = SHIPPING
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
        f"{base}/admin/settings/shipping",
        {
            "title": SHIPPING["title"],
            "lede": SHIPPING["lede"],
            "sections": SHIPPING["sections"],
        },
        token=token,
    )
    print("production API shipping OK:", updated.get("title"), "sections=", len(updated.get("sections") or []))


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
