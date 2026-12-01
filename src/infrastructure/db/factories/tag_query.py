__all__ = ["TagQueryFactory"]

from infrastructure.db.factories.base import BaseFactory
from infrastructure.db.models import TagQueryModel
from queries.entities import TagQuery


class TagQueryFactory(BaseFactory):
    @classmethod
    def orm_to_domain(cls, orm_model: TagQueryModel) -> TagQuery:
        return TagQuery(
            id=orm_model.id,
            division_id=orm_model.division_id,
            division_name=orm_model.division.division_name,
            tags=orm_model.tags,
        )

    @classmethod
    def domain_to_orm(cls, domain_model: TagQuery) -> TagQueryModel:
        return TagQueryModel(
            id=domain_model.id,
            division_id=domain_model.division_id,
            tags=domain_model.tags,
        )
