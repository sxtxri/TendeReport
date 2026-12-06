"""tender divisions many to many

Revision ID: 58c9046d6213
Revises: 761e47546408
Create Date: 2026-12-02 07:15:50.633830

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "58c9046d6213"
down_revision: Union[str, Sequence[str], None] = "761e47546408"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "tender_division",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("tender_id", sa.Integer(), nullable=False),
        sa.Column("division_id", sa.Integer(), nullable=False),
        sa.Column(
            "scoring",
            sa.Integer(),
            nullable=False,
            comment="Скоринг (оценка релевантности) сопоставления тендера с подразделением",
        ),
        sa.ForeignKeyConstraint(["division_id"], ["division.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["tender_id"], ["tender.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tender_id", "division_id"),
    )
    op.create_index(op.f("ix_tender_division_division_id"), "tender_division", ["division_id"], unique=False)
    op.create_index(op.f("ix_tender_division_tender_id"), "tender_division", ["tender_id"], unique=False)

    op.drop_index(op.f("ix_tender_division_id"), table_name="tender")
    op.drop_constraint(op.f("tender_division_id_fkey"), "tender", type_="foreignkey")
    op.drop_column("tender", "scoring")
    op.drop_column("tender", "division_id")


def downgrade() -> None:
    """Downgrade schema."""
    op.add_column("tender", sa.Column("division_id", sa.INTEGER(), autoincrement=False, nullable=True))
    op.add_column("tender", sa.Column("scoring", sa.INTEGER(), autoincrement=False, nullable=True))
    op.create_foreign_key(
        op.f("tender_division_id_fkey"), "tender", "division", ["division_id"], ["id"], ondelete="SET NULL"
    )
    op.create_index(op.f("ix_tender_division_id"), "tender", ["division_id"], unique=False)

    op.drop_index(op.f("ix_tender_division_tender_id"), table_name="tender_division")
    op.drop_index(op.f("ix_tender_division_division_id"), table_name="tender_division")
    op.drop_table("tender_division")
