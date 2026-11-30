import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.db.models import InventoryItem, Product, Setting, User

SEED_DIR = Path(__file__).resolve().parents[2] / "seed"
CATALOG_FILE = SEED_DIR / "catalog.json"
SETTINGS_FILE = SEED_DIR / "settings.json"


def seed_settings(session: Session, *, upsert: bool = False) -> None:
    """Inserta términos/privacidad. Con upsert=True actualiza el contenido legal."""
    if not SETTINGS_FILE.exists():
        return
    payload = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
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
    if changed:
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

    if session.scalar(select(Product.id).limit(1)):
        return

    payload = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
    seen_ids: set[str] = set()
    for item in payload["products"]:
        if item["id"] in seen_ids:
            continue
        seen_ids.add(item["id"])
        product = Product(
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
        )
        session.add(product)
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
    try:
        session.commit()
    except Exception:
        session.rollback()
        if session.scalar(select(Product.id).limit(1)):
            return
        raise
