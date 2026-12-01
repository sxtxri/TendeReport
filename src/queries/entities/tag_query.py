__all__ = ["TagQuery"]

from common.types import DivisionId, DivisionName, TagQueryId
from queries.entities.base import Entity


class TagQuery(Entity):
    id: TagQueryId
    division_id: DivisionId
    division_name: DivisionName
    tags: list[str]

    @property
    def entity_id(self) -> TagQueryId:
        return self.id
