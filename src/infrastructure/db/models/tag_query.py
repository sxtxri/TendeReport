__all__ = ["TagQueryModel"]


from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from common.types import DivisionId
from infrastructure.db.models.base import ModelBase
from infrastructure.db.models.division import DivisionModel


class TagQueryModel(ModelBase):
    __tablename__ = "tag_query"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    division_id: Mapped[DivisionId] = mapped_column(
        ForeignKey("division.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    tags: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)

    division: Mapped[DivisionModel] = relationship("DivisionModel")
