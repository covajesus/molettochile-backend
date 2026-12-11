import json
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.models import (
    Category,
    Collection,
    InventoryItem,
    Product,
    Setting,
    Slide,
    Subcategory,
    User,
)
from app.services.settings_service import STORE_SETTING_DEFAULTS

SEED_DIR = Path(__file__).resolve().parents[2] / "seed"
CATALOG_FILE = SEED_DIR / "catalog.json"
SETTINGS_FILE = SEED_DIR / "settings.json"
CONTENT_FILE = SEED_DIR / "content_pages.json"

DEFAULT_COLLECTIONS = [
    {
        "slug": "temporada",
        "name": "Temporada",
        "kind": "collection",
        "headline": "Nueva colección",
        "concept": "Concepto editorial",
        "line": "Lo esencial de la temporada.",
        "image": "/products/moletto/Everest_cafe.png",
        "sort_order": 1,
    },
    {
        "slug": "esenciales",
        "name": "Esenciales",
        "kind": "collection",
        "headline": "Esenciales",
        "concept": "Básicos que no fallan",
        "line": "Básicos que no fallan.",
        "image": "/products/moletto/Adulto_gris.png",
        "sort_order": 2,
    },
    {
        "slug": "packs",
        "name": "Packs",
        "kind": "collection",
        "headline": "Packs",
        "concept": "Sets para regalar",
        "line": "Packs y sets para regalar.",
        "image": "/products/moletto/Adulto_crema.png",
        "sort_order": 3,
    },
    {
        "slug": "recien-llegados",
        "name": "Recién llegados",
        "kind": "news",
        "headline": "Novedades",
        "concept": "Lo último en llegar",
        "line": "Lo último en llegar a Moletto.",
        "image": "/products/moletto/Baby_arcilla.png",
        "sort_order": 4,
    },
    {
        "slug": "lanzamientos",
        "name": "Lanzamientos",
        "kind": "news",
        "headline": "Lanzamientos",
        "concept": "Nuevos drops de la marca",
        "line": "Nuevos lanzamientos de la marca.",
        "image": "/products/moletto/Everest_cafe.png",
        "sort_order": 5,
    },
]

DEFAULT_CATEGORIES = [
    {
        "slug": "women",
        "name": "Mujer",
        "line": "Calcetines, pantys y ropa interior para ella.",
        "image": "/products/moletto/Adulto_beige.png",
        "sort_order": 1,
        "subs": [
            {"slug": "calcetines", "name": "Calcetines", "sort_order": 1},
            {"slug": "pantys-y-medias", "name": "Pantys y medias", "sort_order": 2},
            {"slug": "ropa-interior", "name": "Ropa interior", "sort_order": 3},
        ],
    },
    {
        "slug": "men",
        "name": "Hombre",
        "line": "Calcetines y ropa interior para él.",
        "image": "/products/moletto/Adulto_azul.png",
        "sort_order": 2,
        "subs": [
            {"slug": "calcetines", "name": "Calcetines", "sort_order": 1},
            {"slug": "ropa-interior", "name": "Ropa interior", "sort_order": 2},
        ],
    },
    {
        "slug": "kids",
        "name": "Infantil",
        "line": "Calcetines y ropa interior para niños y niñas.",
        "image": "/products/moletto/Baby_azul.png",
        "sort_order": 3,
        "subs": [
            {"slug": "ninos", "name": "Niños", "shop_slug": "kids", "sort_order": 1},
            {"slug": "ninas", "name": "Niñas", "shop_slug": "girls", "sort_order": 2},
            {"slug": "escolar", "name": "Escolar", "sort_order": 3},
            {"slug": "calcetines", "name": "Calcetines", "sort_order": 4},
            {"slug": "ropa-interior", "name": "Ropa interior", "sort_order": 5},
        ],
    },
]


def _upsert_settings_payload(session: Session, payload: dict, *, upsert: bool = False) -> bool:
    changed = False
    for key, item in payload.items():
        row = session.get(Setting, key)
        title = item.get("title") or ""
        lede = item.get("lede") or ""
        value = json.dumps(item.get("sections") or [], ensure_ascii=False)
        if row:
            if not upsert:
                continue
            row.title = title
            row.lede = lede
            row.value = value
        else:
            session.add(Setting(key=key, title=title, lede=lede, value=value))
        changed = True
    return changed


def seed_store_settings(session: Session) -> bool:
    """IVA + flags Klap (Checkout Flex); solo inserta si faltan."""
    changed = False
    for key, defaults in STORE_SETTING_DEFAULTS.items():
        if session.get(Setting, key):
            continue
        session.add(
            Setting(
                key=key,
                title=defaults["title"],
                lede=defaults["lede"],
                value=defaults["value"],
            )
        )
        changed = True
    return changed


def seed_settings(session: Session, *, upsert: bool = False) -> None:
    """Inserta términos/privacidad, páginas de contenido e IVA/Klap."""
    changed = False
    if SETTINGS_FILE.exists():
        payload = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        changed = _upsert_settings_payload(session, payload, upsert=upsert) or changed
    if CONTENT_FILE.exists():
        payload = json.loads(CONTENT_FILE.read_text(encoding="utf-8"))
        changed = _upsert_settings_payload(session, payload, upsert=upsert) or changed
    changed = seed_store_settings(session) or changed
    if changed:
        session.commit()


def _product_from_item(item: dict) -> Product:
    return Product(
        id=item["id"],
        slug=item["slug"],
        name=item["name"],
        audience=item["audience"],
        group_name=item["group"],
        type_name=item["type"],
        kind=item.get("kind") or "piece",
        line=item.get("line") or "esencial",
        price=item["price"],
        compare_at=item.get("compareAt"),
        lead=bool(item.get("lead")),
        featured=bool(item.get("featured")),
        colors=json.dumps(item.get("colors") or [], ensure_ascii=False),
        sizes=json.dumps(item.get("sizes") or [], ensure_ascii=False),
        image=item.get("image") or "",
        photos=json.dumps(item["photos"], ensure_ascii=False) if item.get("photos") else None,
        composition=item.get("composition") or "",
        description=item.get("description") or "",
        care=item.get("care") or "",
        active=True,
    )


def _seed_inventory(session: Session, item: dict) -> None:
    colors = item.get("colors") or ["Único"]
    sizes = item.get("sizes") or ["U"]
    for color in colors:
        for size in sizes:
            session.add(
                InventoryItem(
                    product_id=item["id"],
                    size=size,
                    color=color,
                    quantity=12,
                )
            )


def seed_catalog(session: Session, *, replace: bool = False) -> None:
    if not CATALOG_FILE.exists():
        return
    payload = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
    has_products = session.scalar(select(Product.id).limit(1))
    if has_products and not replace:
        return

    if replace and has_products:
        session.execute(delete(InventoryItem))
        session.execute(delete(Product))
        session.commit()

    seen_ids: set[str] = set()
    for item in payload.get("products") or []:
        if item["id"] in seen_ids:
            continue
        seen_ids.add(item["id"])
        session.add(_product_from_item(item))
        _seed_inventory(session, item)
    session.commit()


def seed_categories(session: Session, *, replace: bool = False) -> None:
    has_categories = session.scalar(select(Category.id).limit(1))
    if has_categories and not replace:
        return
    if replace and has_categories:
        session.execute(delete(Subcategory))
        session.execute(delete(Category))
        session.commit()

    for item in DEFAULT_CATEGORIES:
        category = Category(
            slug=item["slug"],
            name=item["name"],
            line=item.get("line") or "",
            image=item.get("image") or "",
            sort_order=int(item.get("sort_order") or 0),
            active=True,
        )
        session.add(category)
        session.flush()
        for sub in item.get("subs") or []:
            session.add(
                Subcategory(
                    category_id=category.id,
                    slug=sub["slug"],
                    name=sub["name"],
                    shop_slug=sub.get("shop_slug") or "",
                    sort_order=int(sub.get("sort_order") or 0),
                    active=True,
                )
            )
    session.commit()


def seed_collections(session: Session, *, replace: bool = False) -> None:
    has_collections = session.scalar(select(Collection.id).limit(1))
    if has_collections and not replace:
        return
    if replace and has_collections:
        session.execute(delete(Collection))
        session.commit()
    for item in DEFAULT_COLLECTIONS:
        session.add(
            Collection(
                slug=item["slug"],
                name=item["name"],
                kind=item.get("kind") or "collection",
                headline=item.get("headline") or "",
                concept=item.get("concept") or "",
                line=item.get("line") or "",
                image=item.get("image") or "",
                sort_order=int(item.get("sort_order") or 0),
                active=True,
            )
        )
    session.commit()


def seed_slides(session: Session, *, replace: bool = False) -> None:
    if not CATALOG_FILE.exists():
        return
    payload = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
    slides = payload.get("slides") or []
    if not slides:
        return
    has_slides = session.scalar(select(Slide.id).limit(1))
    if has_slides and not replace:
        return
    if replace and has_slides:
        session.execute(delete(Slide))
        session.commit()
    for item in slides:
        session.add(
            Slide(
                sort_order=int(item.get("sort_order") or 0),
                placement=item.get("placement") or "home",
                title=item.get("title") or "",
                text=item.get("text") or "",
                cta_label=item.get("cta_label") or "",
                cta_to=item.get("cta_to") or "",
                image=item.get("image") or "",
                image_tablet=item.get("image_tablet") or "",
                image_mobile=item.get("image_mobile") or "",
                active=bool(item.get("active", True)),
            )
        )
    session.commit()


def seed_if_empty(session: Session) -> None:
    admin = session.scalar(select(User).where(User.email == settings.admin_email))
    if not admin:
        session.add(
            User(
                email=settings.admin_email,
                name=settings.admin_name,
                hashed_password=hash_password(settings.admin_password),
                role="admin",
            )
        )
        session.commit()

    seed_settings(session)
    seed_catalog(session)
    seed_categories(session)
    seed_collections(session)
    seed_slides(session)
