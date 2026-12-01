"""add tag query table

Revision ID: 761e47546408
Revises: bc0ed37bd6bf
Create Date: 2026-12-02 03:46:45.938152

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "761e47546408"
down_revision: Union[str, Sequence[str], None] = "bc0ed37bd6bf"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "tag_query",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("division_id", sa.Integer(), nullable=False),
        sa.Column("tags", postgresql.ARRAY(sa.String()), nullable=False),
        sa.ForeignKeyConstraint(
            ["division_id"],
            ["division.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_tag_query_division_id"),
        "tag_query",
        ["division_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_tag_query_division_id"), table_name="tag_query")
    op.drop_table("tag_query")
