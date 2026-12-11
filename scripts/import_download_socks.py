"""Importa fotos de Descargas como productos Moletto (calcetines)."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.db.session import SessionLocal, init_db  # noqa: E402
from app.repositories.product_repository import ProductRepository  # noqa: E402
from app.services.catalog_service import CatalogService  # noqa: E402

DOWNLOADS = Path.home() / "Downloads"
UPLOAD_DIR = ROOT / "uploads" / "products"

# Solo el lote de calcetines recién bajado (9.21.xx)
PRODUCTS = [
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.27 PM.jpeg",
        "name": "Pack Calcetines 3D Personajes",
        "audience": "kids",
        "group": "Calcetines",
        "type": "Novedades",
        "line": "recien-llegados",
        "price": 12990,
        "compareAt": 15990,
        "colors": ["Marshall", "Bingo", "Spider-Man", "Woody", "Buzz"],
        "sizes": ["23-26", "27-30", "31-34"],
        "featured": True,
        "lead": True,
        "composition": "80% algodón, 15% poliéster, 5% elastano",
        "description": "Pack infantil con personajes en relieve 3D. Suaves, con brazos de peluche y toque divertido para el día a día.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.27 PM (1).jpeg",
        "name": "Calcetines Rayados Esenciales",
        "audience": "women",
        "group": "Calcetines",
        "type": "Básicos",
        "line": "esenciales",
        "price": 7990,
        "compareAt": None,
        "colors": ["Negro gris", "Gris café", "Crema", "Chocolate", "Beige"],
        "sizes": ["35-38", "39-42"],
        "featured": True,
        "lead": False,
        "composition": "75% algodón peinado, 20% poliéster, 5% elastano",
        "description": "Crew rayados en tonos neutros, tejido acanalado y logo Moletto bordado. Ideales para uso diario.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.27 PM (2).jpeg",
        "name": "Calcetines Animal Print",
        "audience": "women",
        "group": "Calcetines",
        "type": "Diseños",
        "line": "temporada",
        "price": 8990,
        "compareAt": 10990,
        "colors": ["Leopardo taupe", "Leopardo negro", "Leopardo crema", "Rosa print", "Café print"],
        "sizes": ["35-38", "39-42"],
        "featured": True,
        "lead": True,
        "composition": "78% algodón, 17% poliéster, 5% elastano",
        "description": "Set con print animal y puños contrastados. Look trendy sin sacrificar comodidad.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.27 PM (3).jpeg",
        "name": "Calcetines Corazones y Puntos",
        "audience": "women",
        "group": "Calcetines",
        "type": "Diseños",
        "line": "esenciales",
        "price": 7490,
        "compareAt": None,
        "colors": ["Crema corazones", "Malva puntos", "Café puntos"],
        "sizes": ["35-38", "39-42"],
        "featured": False,
        "lead": False,
        "composition": "80% algodón, 15% poliéster, 5% elastano",
        "description": "Trío suave con motivos de corazones y lunares. Perfectos para combinar con outfits casuales.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.27 PM (4).jpeg",
        "name": "Calcetines Botánicos Jacquard",
        "audience": "women",
        "group": "Calcetines",
        "type": "Diseños",
        "line": "temporada",
        "price": 9990,
        "compareAt": 11990,
        "colors": ["Escamas rosa", "Verde floral", "Azul tulipán", "Khaki fauna"],
        "sizes": ["35-38", "39-42"],
        "featured": True,
        "lead": False,
        "composition": "70% algodón, 25% poliéster, 5% elastano",
        "description": "Jacquard con flores, aves y texturas. Puntera en color de contraste y branding Moletto.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.28 PM.jpeg",
        "name": "Calcetines Térmicos Camel Wool",
        "audience": "men",
        "group": "Calcetines",
        "type": "Térmicos",
        "line": "esenciales",
        "price": 11990,
        "compareAt": 13990,
        "colors": ["Camel"],
        "sizes": ["39-42", "43-46"],
        "featured": True,
        "lead": True,
        "composition": "60% lana, 35% acrílico, 5% elastano",
        "description": "Pack térmico grueso color camel, ideal para frío. Puño reforzado y soporte de arco.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.28 PM (1).jpeg",
        "name": "Pack Calcetines Invierno Marl",
        "audience": "men",
        "group": "Calcetines",
        "type": "Térmicos",
        "line": "temporada",
        "price": 10990,
        "compareAt": None,
        "colors": ["Rayado gris", "Oliva", "Negro jaspe", "Carbón"],
        "sizes": ["39-42", "43-46"],
        "featured": False,
        "lead": False,
        "composition": "55% lana, 40% acrílico, 5% elastano",
        "description": "Cuatro pares de invierno con tejido jaspeado y talón reforzado. Perfectos para botas.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.28 PM (2).jpeg",
        "name": "Calcetines Rib Jaspeados",
        "audience": "women",
        "group": "Calcetines",
        "type": "Básicos",
        "line": "esenciales",
        "price": 8490,
        "compareAt": 9990,
        "colors": ["Durazno", "Verde bosque", "Navy", "Negro"],
        "sizes": ["35-38", "39-42"],
        "featured": True,
        "lead": False,
        "composition": "78% algodón, 17% poliéster, 5% elastano",
        "description": "Crew acanalados con efecto jaspe y logo Moletto en hilo metálico. Pack de 4 colores.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.28 PM (3).jpeg",
        "name": "Calcetines Mini Corazones",
        "audience": "women",
        "group": "Calcetines",
        "type": "Diseños",
        "line": "esenciales",
        "price": 7990,
        "compareAt": None,
        "colors": ["Carbón", "Crema", "Malva", "Chocolate", "Taupe", "Rosa"],
        "sizes": ["35-38", "39-42"],
        "featured": False,
        "lead": False,
        "composition": "80% algodón, 15% poliéster, 5% elastano",
        "description": "Seis pares con mini corazones en tonos tierra y pasteles. Suaves y livianos.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.28 PM (4).jpeg",
        "name": "Calcetines Soft Neutrales",
        "audience": "women",
        "group": "Calcetines",
        "type": "Básicos",
        "line": "esenciales",
        "price": 6990,
        "compareAt": None,
        "colors": ["Taupe", "Crema", "Gris"],
        "sizes": ["35-38", "39-42"],
        "featured": False,
        "lead": False,
        "composition": "82% algodón peinado, 13% poliéster, 5% elastano",
        "description": "Trío ribbed en neutros suaves. Cómodos para oficina o casa.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.29 PM.jpeg",
        "name": "Calcetines Rib Cremosos",
        "audience": "women",
        "group": "Calcetines",
        "type": "Básicos",
        "line": "esenciales",
        "price": 7290,
        "compareAt": None,
        "colors": ["Malva", "Hueso", "Gris melange"],
        "sizes": ["35-38", "39-42"],
        "featured": False,
        "lead": False,
        "composition": "80% algodón, 15% poliéster, 5% elastano",
        "description": "Pack de tres pares acanalados en tonos crema y gris. Acabado premium Moletto.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.29 PM (1).jpeg",
        "name": "Calcetines Urban Stripe",
        "audience": "men",
        "group": "Calcetines",
        "type": "Básicos",
        "line": "esenciales",
        "price": 7790,
        "compareAt": 8990,
        "colors": ["Negro", "Gris", "Azul"],
        "sizes": ["39-42", "43-46"],
        "featured": False,
        "lead": False,
        "composition": "75% algodón, 20% poliéster, 5% elastano",
        "description": "Rayas urbanas en tonos sobrios. Resistentes al uso diario y al lavado frecuente.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.29 PM (2).jpeg",
        "name": "Calcetines Pastel Kids",
        "audience": "kids",
        "group": "Calcetines",
        "type": "Básicos",
        "line": "esenciales",
        "price": 5990,
        "compareAt": None,
        "colors": ["Rosa", "Celeste", "Menta", "Lila"],
        "sizes": ["23-26", "27-30", "31-34"],
        "featured": True,
        "lead": False,
        "composition": "85% algodón, 10% poliéster, 5% elastano",
        "description": "Pack infantil en pasteles suaves. Elásticos cómodos que no marcan la pierna.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.29 PM (3).jpeg",
        "name": "Calcetines Deportivos Performance",
        "audience": "men",
        "group": "Calcetines",
        "type": "Deportivos",
        "line": "temporada",
        "price": 8990,
        "compareAt": None,
        "colors": ["Negro", "Gris", "Navy"],
        "sizes": ["39-42", "43-46"],
        "featured": False,
        "lead": False,
        "composition": "60% algodón, 30% poliéster, 10% elastano",
        "description": "Amortiguación en planta y zona de ventilación. Pensados para entrenamiento y caminata.",
    },
    {
        "file": "WhatsApp Image 2026-12-04 at 9.21.29 PM (4).jpeg",
        "name": "Calcetines Classic Crew Pack",
        "audience": "women",
        "group": "Calcetines",
        "type": "Básicos",
        "line": "esenciales",
        "price": 8190,
        "compareAt": 9990,
        "colors": ["Negro", "Blanco", "Gris", "Beige"],
        "sizes": ["35-38", "39-42"],
        "featured": True,
        "lead": True,
        "composition": "80% algodón, 15% poliéster, 5% elastano",
        "description": "El pack básico Moletto: cuatro colores esenciales con ajuste firme y costura plana.",
    },
]


def slugify(value: str) -> str:
    import unicodedata
    import re

    text = unicodedata.normalize("NFD", value)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "producto"


def copy_image(src_name: str) -> str:
    src = DOWNLOADS / src_name
    if not src.exists():
        raise FileNotFoundError(src)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    dest_name = f"{uuid4().hex}.jpeg"
    dest = UPLOAD_DIR / dest_name
    shutil.copy2(src, dest)
    return f"/media/uploads/products/{dest_name}"


def main() -> None:
    init_db()
    session = SessionLocal()
    created = 0
    skipped = 0
    try:
        service = CatalogService(ProductRepository(session))
        for item in PRODUCTS:
            src = DOWNLOADS / item["file"]
            if not src.exists():
                print(f"SKIP missing file: {item['file']}")
                skipped += 1
                continue
            base_slug = slugify(item["name"])
            slug = base_slug
            n = 2
            while service.products.get_by_slug(slug):
                slug = f"{base_slug}-{n}"
                n += 1
            url = copy_image(item["file"])
            payload = {
                "slug": slug,
                "name": item["name"],
                "audience": item["audience"],
                "group": item["group"],
                "type": item["type"],
                "kind": "sock",
                "line": item["line"],
                "price": item["price"],
                "compareAt": item["compareAt"],
                "lead": item["lead"],
                "featured": item["featured"],
                "colors": item["colors"],
                "sizes": item["sizes"],
                "image": url,
                "photos": [url],
                "composition": item["composition"],
                "description": item["description"],
                "care": "Lavar a máquina en agua fría. No usar blanqueador. Secar a la sombra.",
                "active": True,
            }
            product = service.create_product(payload)
            created += 1
            print(f"OK {product['id']} · {product['name']} · {product['slug']}")
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    print(f"\nListo: {created} creados, {skipped} omitidos.")


if __name__ == "__main__":
    main()
