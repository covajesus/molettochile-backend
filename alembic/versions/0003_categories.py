"""categories + subcategories

Revision ID: 0003_categories
Revises: 0002_slides_checkout
Create Date: 2026-12-11

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_categories"
down_revision: Union[str, None] = "0002_slides_checkout"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _table_exists(name: str) -> bool:
    bind = op.get_bind()
    rows = bind.exec_driver_sql("SHOW TABLES").fetchall()
    names = {str(r[0]) for r in rows}
    return name in names


def upgrade() -> None:
    if not _table_exists("categories"):
        op.create_table(
            "categories",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("slug", sa.String(80), nullable=False),
            sa.Column("name", sa.String(120), nullable=False),
            sa.Column("line", sa.String(255), nullable=False, server_default=""),
            sa.Column("image", sa.String(255), nullable=False, server_default=""),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        )
        op.create_index("ix_categories_slug", "categories", ["slug"], unique=True)
        op.create_index("ix_categories_sort_order", "categories", ["sort_order"])

    if not _table_exists("subcategories"):
        op.create_table(
            "subcategories",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id"), nullable=False),
            sa.Column("slug", sa.String(80), nullable=False),
            sa.Column("name", sa.String(120), nullable=False),
            sa.Column("shop_slug", sa.String(80), nullable=False, server_default=""),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        )
        op.create_index("ix_subcategories_category_id", "subcategories", ["category_id"])
        op.create_index("ix_subcategories_slug", "subcategories", ["slug"])
        op.create_index("ix_subcategories_sort_order", "subcategories", ["sort_order"])


def downgrade() -> None:
    if _table_exists("subcategories"):
        op.drop_table("subcategories")
    if _table_exists("categories"):
        op.drop_table("categories")
