"""Crea/aplica esquema y carga settings legales (terms + privacy)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from alembic import command
from alembic.config import Config

from app.core.config import settings
from app.db.seed import seed_if_empty, seed_settings
from app.db.session import SessionLocal, init_db


def run() -> None:
    print(f"DB: {settings.database_url.split('@')[-1]}")
    alembic_cfg = Config(str(ROOT / "alembic.ini"))
    alembic_cfg.set_main_option("sqlalchemy.url", settings.database_url)

    # Fallback si aún no hay revisiones: create_all
    versions = ROOT / "alembic" / "versions"
    versions.mkdir(parents=True, exist_ok=True)
    has_revisions = any(versions.glob("*.py"))
    if has_revisions:
        print("Aplicando migraciones Alembic…")
        command.upgrade(alembic_cfg, "head")
    else:
        print("Sin revisiones aún — create_all + stamp…")
        init_db()
        try:
            command.stamp(alembic_cfg, "head")
        except Exception:
            pass

    session = SessionLocal()
    try:
        seed_if_empty(session)
        seed_settings(session, upsert=True)
        rows = session.execute(__import__("sqlalchemy").text("SELECT `key`, title FROM settings")).all()
        print("Settings cargados:")
        for key, title in rows:
            print(f"  - {key}: {title}")
    finally:
        session.close()
    print("OK")


if __name__ == "__main__":
    run()
