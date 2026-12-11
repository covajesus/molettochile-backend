"""slides + checkout sessions + order payment fields

Revision ID: 0002_slides_checkout
Revises: 0001_initial
Create Date: 2026-12-09

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_slides_checkout"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _table_exists(name: str) -> bool:
    bind = op.get_bind()
    rows = bind.exec_driver_sql("SHOW TABLES").fetchall()
    names = {str(r[0]) for r in rows}
    return name in names


def _column_exists(table: str, column: str) -> bool:
    bind = op.get_bind()
    rows = bind.exec_driver_sql(f"SHOW COLUMNS FROM `{table}`").fetchall()
    return column in {str(r[0]) for r in rows}


def upgrade() -> None:
    if not _table_exists("slides"):
        op.create_table(
            "slides",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("placement", sa.String(40), nullable=False, server_default="home"),
            sa.Column("title", sa.String(200), nullable=False, server_default=""),
            sa.Column("text", sa.Text(), nullable=False),
            sa.Column("cta_label", sa.String(80), nullable=False, server_default=""),
            sa.Column("cta_to", sa.String(255), nullable=False, server_default=""),
            sa.Column("image", sa.String(255), nullable=False, server_default=""),
            sa.Column("image_tablet", sa.String(255), nullable=False, server_default=""),
            sa.Column("image_mobile", sa.String(255), nullable=False, server_default=""),
            sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        )
        op.create_index("ix_slides_sort_order", "slides", ["sort_order"])
        op.create_index("ix_slides_placement", "slides", ["placement"])

    if not _table_exists("checkout_sessions"):
        op.create_table(
            "checkout_sessions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("reference", sa.String(40), nullable=False),
            sa.Column("status", sa.String(40), nullable=False, server_default="pending"),
            sa.Column("customer_email", sa.String(160), nullable=False),
            sa.Column("customer_name", sa.String(160), nullable=False),
            sa.Column("customer_phone", sa.String(40), nullable=False, server_default=""),
            sa.Column("address_json", sa.Text(), nullable=False),
            sa.Column("lines_json", sa.Text(), nullable=False),
            sa.Column("subtotal", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("shipping", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("total", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("payment_provider", sa.String(40), nullable=False, server_default="checkout_flex"),
            sa.Column("external_order_id", sa.String(120), nullable=False, server_default=""),
            sa.Column("redirect_url", sa.String(500), nullable=False, server_default=""),
            sa.Column("provider_payload", sa.Text(), nullable=False),
            sa.Column("order_id", sa.Integer(), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_checkout_sessions_reference", "checkout_sessions", ["reference"], unique=True)
        op.create_index("ix_checkout_sessions_external_order_id", "checkout_sessions", ["external_order_id"])

    cols = [
        ("reference", "VARCHAR(40) NOT NULL DEFAULT ''"),
        ("customer_phone", "VARCHAR(40) NOT NULL DEFAULT ''"),
        ("address_json", "TEXT NULL"),
        ("subtotal", "INT NOT NULL DEFAULT 0"),
        ("shipping", "INT NOT NULL DEFAULT 0"),
        ("payment_provider", "VARCHAR(40) NOT NULL DEFAULT ''"),
        ("external_order_id", "VARCHAR(120) NOT NULL DEFAULT ''"),
        ("provider_payload", "TEXT NULL"),
    ]
    for name, ddl in cols:
        if not _column_exists("orders", name):
            op.execute(sa.text(f"ALTER TABLE orders ADD COLUMN {name} {ddl}"))
    if not _column_exists("orders", "address_json"):
        pass
    op.execute(sa.text("UPDATE orders SET address_json='{}' WHERE address_json IS NULL"))
    op.execute(sa.text("UPDATE orders SET provider_payload='{}' WHERE provider_payload IS NULL"))
    try:
        op.create_index("ix_orders_reference", "orders", ["reference"])
    except Exception:
        pass


def downgrade() -> None:
    try:
        op.drop_index("ix_orders_reference", table_name="orders")
    except Exception:
        pass
    for name in (
        "provider_payload",
        "external_order_id",
        "payment_provider",
        "shipping",
        "subtotal",
        "address_json",
        "customer_phone",
        "reference",
    ):
        if _column_exists("orders", name):
            op.execute(sa.text(f"ALTER TABLE orders DROP COLUMN {name}"))
    if _table_exists("checkout_sessions"):
        op.drop_table("checkout_sessions")
    if _table_exists("slides"):
        op.drop_table("slides")
