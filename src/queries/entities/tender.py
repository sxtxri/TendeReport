__all__ = ["Tender"]

from datetime import datetime
from decimal import Decimal

from common.types import TenderId
from queries.entities.base import Entity
from queries.entities.tender_division_match import TenderDivisionMatch


class Tender(Entity):
    id: TenderId | None = None

    title: str
    company: str
    city: str | None
    description: str | None
    estimated_price: Decimal | None
    divisions: list[TenderDivisionMatch] = []

    published_at: datetime | None
    application_deadline: datetime | None
    contract_deadline: datetime | None
    summary_deadline: datetime | None

    platform_url: str | None

    created_at: datetime | None = None
    updated_at: datetime | None = None

    @property
    def entity_id(self) -> TenderId | None:
        return self.id
