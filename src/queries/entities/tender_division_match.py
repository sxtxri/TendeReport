__all__ = ["TenderDivisionMatch"]

from common.types import DivisionId, DivisionName
from queries.entities.base import ValueObject


class TenderDivisionMatch(ValueObject):
    division_id: DivisionId
    division_name: DivisionName
    scoring: int
