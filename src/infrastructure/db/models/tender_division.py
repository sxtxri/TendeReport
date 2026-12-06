__all__ = ["TenderDivisionModel"]


from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.db.models.base import ModelBase
from infrastructure.db.models.division import DivisionModel


class TenderDivisionModel(ModelBase):
    __tablename__ = "tender_division"
    __table_args__ = (UniqueConstraint("tender_id", "division_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    tender_id: Mapped[int] = mapped_column(
        ForeignKey("tender.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    division_id: Mapped[int] = mapped_column(
        ForeignKey("division.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    scoring: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Скоринг (оценка релевантности) сопоставления тендера с подразделением",
    )

    division: Mapped[DivisionModel] = relationship("DivisionModel")
