"""collections table

Revision ID: 0004_collections
Revises: 0003_categories
Create Date: 2026-12-11

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004_collections"
down_revision: Union[str, None] = "0003_categories"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _table_exists(name: str) -> bool:
    bind = op.get_bind()
    rows = bind.exec_driver_sql("SHOW TABLES").fetchall()
    names = {str(r[0]) for r in rows}
    return name in names


def upgrade() -> None:
    if not _table_exists("collections"):
        op.create_table(
            "collections",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("slug", sa.String(80), nullable=False),
            sa.Column("name", sa.String(120), nullable=False),
            sa.Column("kind", sa.String(40), nullable=False, server_default="collection"),
            sa.Column("headline", sa.String(200), nullable=False, server_default=""),
            sa.Column("concept", sa.String(255), nullable=False, server_default=""),
            sa.Column("line", sa.String(255), nullable=False, server_default=""),
            sa.Column("image", sa.String(255), nullable=False, server_default=""),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        )
        op.create_index("ix_collections_slug", "collections", ["slug"], unique=True)
        op.create_index("ix_collections_kind", "collections", ["kind"])
        op.create_index("ix_collections_sort_order", "collections", ["sort_order"])


def downgrade() -> None:
    if _table_exists("collections"):
        op.drop_table("collections")
