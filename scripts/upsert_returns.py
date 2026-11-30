"""Upsert returns setting into seed JSON, local DB, and production API."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

RETURNS = {
    "title": "Política de Cambios, Devoluciones y Garantía Legal",
    "lede": "Homologada según Ley N° 19.496 y Reglamento sobre Exclusiones al Derecho a Retracto",
    "sections": [
        {
            "title": "1. Derecho a Retracto en Compras Online (10 días corridos)",
            "paragraphs": [
                "En conformidad con el artículo 3° bis de la Ley N° 19.496, puedes arrepentirte de tu compra realizada en www.moletto.cl dentro de los 10 días corridos siguientes a la recepción del pedido, sin necesidad de expresar causa, sujeto a las siguientes condiciones:",
                "Condiciones del producto: La prenda debe devolverse sin uso, sin lavado, sin manchas ni olores, con todas sus etiquetas originales adheridas y en su empaque original intacto, acompañada de la boleta o factura.",
                "Exclusión por higiene y uso personal: De acuerdo con el Reglamento sobre Exclusiones al Derecho a Retracto, NO procederá el retracto ni devolución respecto de prendas de uso personal o higiene selladas —tales como ropa interior (calzones, bóxer, slips, colaless, bikinis, sostenes/petos íntimos), pantys, medias y calcetines— cuando sus sellos de seguridad, cintas protectoras o empaques originales hayan sido abiertos, rotos o retirados tras la entrega.",
                "Reembolso: Una vez recibido y validado el estado del producto en bodega, Moletto devolverá el 100% de lo pagado (incluyendo el despacho original estándar) mediante transferencia bancaria o reversa al mismo medio de pago dentro de un plazo máximo de 15 días hábiles. El costo de envío para retornar el producto a bodega es de cargo del cliente.",
            ],
        },
        {
            "title": "2. Cambio Voluntario Moletto (30 días corridos)",
            "paragraphs": [
                "Adicionalmente al derecho legal, Moletto te ofrece 30 días corridos desde la recepción de tu pedido (o desde la fecha de compra en tiendas físicas, si aplica) para cambiar talla o color de prendas habilitadas (como camisetas, pijamas o packs cerrados), sujeto a disponibilidad de stock. El producto debe estar sin uso, con sus etiquetas y empaque original en perfecto estado, presentando la boleta o ticket de cambio. Se excluyen prendas de ropa interior, pantys y calcetines cuyo empaque o sello haya sido abierto.",
            ],
        },
        {
            "title": "3. Garantía Legal (6 meses)",
            "paragraphs": [
                "De acuerdo con los artículos 19, 20 y 21 de la Ley N° 19.496, si un producto presenta fallas de fabricación, defectos de costuras, elásticos o materialidad dentro de los 6 meses siguientes a su recepción, tienes derecho a elegir libremente entre:",
                "1. Reparación gratuita del producto;",
                "2. Cambio o reposición por un producto nuevo de iguales características; o",
                "3. Devolución íntegra del monto pagado.",
                "La garantía legal no cubre el desgaste natural por uso ni daños provocados por un lavado o secado inadecuado distinto al indicado en la etiqueta. Ante una falla de fábrica comprobada, Moletto cubrirá todos los costos de retiro y despacho.",
            ],
        },
        {
            "title": "4. Paso a Paso para Solicitar un Cambio, Retracto o Garantía",
            "paragraphs": [
                "Paso 1 (Contacto): Escríbenos a [servicioalcliente@moletto.cl] o al WhatsApp [+56 9 XXXX XXXX] indicando tu número de pedido, motivo de la solicitud y adjuntando tu boleta (y fotografías en caso de falla).",
                "Paso 2 (Validación): Nuestro equipo de Postventa te responderá en un máximo de 48 horas hábiles con las instrucciones y dirección de envío hacia bodega.",
                "Paso 3 (Resolución): Una vez recepcionado y revisado el paquete en bodega, procesaremos tu cambio o reembolso vía transferencia bancaria dentro de los plazos informados.",
            ],
        },
    ],
}


def update_seed_file() -> None:
    path = ROOT / "seed" / "settings.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["returns"] = RETURNS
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
        f"{base}/admin/settings/returns",
        {
            "title": RETURNS["title"],
            "lede": RETURNS["lede"],
            "sections": RETURNS["sections"],
        },
        token=token,
    )
    print(
        "production API returns OK:",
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
