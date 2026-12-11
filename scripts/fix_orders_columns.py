import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sqlalchemy import text

from app.db.session import engine


def main() -> None:
    with engine.begin() as conn:
        cols = {r[0] for r in conn.execute(text("SHOW COLUMNS FROM orders")).fetchall()}
        alters = []
        if "reference" not in cols:
            alters.append("ADD COLUMN reference VARCHAR(40) NOT NULL DEFAULT ''")
        if "customer_phone" not in cols:
            alters.append("ADD COLUMN customer_phone VARCHAR(40) NOT NULL DEFAULT ''")
        if "address_json" not in cols:
            alters.append("ADD COLUMN address_json TEXT NULL")
        if "subtotal" not in cols:
            alters.append("ADD COLUMN subtotal INT NOT NULL DEFAULT 0")
        if "shipping" not in cols:
            alters.append("ADD COLUMN shipping INT NOT NULL DEFAULT 0")
        if "payment_provider" not in cols:
            alters.append("ADD COLUMN payment_provider VARCHAR(40) NOT NULL DEFAULT ''")
        if "external_order_id" not in cols:
            alters.append("ADD COLUMN external_order_id VARCHAR(120) NOT NULL DEFAULT ''")
        if "provider_payload" not in cols:
            alters.append("ADD COLUMN provider_payload TEXT NULL")
        for clause in alters:
            conn.execute(text(f"ALTER TABLE orders {clause}"))
            print("orders", clause)
        conn.execute(text("UPDATE orders SET address_json='{}' WHERE address_json IS NULL"))
        conn.execute(text("UPDATE orders SET provider_payload='{}' WHERE provider_payload IS NULL"))
        try:
            conn.execute(
                text(
                    "UPDATE alembic_version SET version_num='0002_slides_checkout' "
                    "WHERE version_num='0001_initial'"
                )
            )
        except Exception as exc:
            print("stamp skip", exc)
        print("done")


if __name__ == "__main__":
    main()
