"""Replace products + slides from seed/catalog.json (local DB)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.db.seed import seed_catalog, seed_slides
from app.db.session import SessionLocal, init_db


def main() -> None:
    init_db()
    session = SessionLocal()
    try:
        seed_catalog(session, replace=True)
        seed_slides(session, replace=True)
        print("catalog + slides reseed OK")
    finally:
        session.close()


if __name__ == "__main__":
    main()
