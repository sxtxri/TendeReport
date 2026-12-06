__all__ = ["PostgresTagQueryRepository"]

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from infrastructure.db.factories import TagQueryFactory
from infrastructure.db.models import TagQueryModel
from infrastructure.db.session import get_db_session
from queries.entities import TagQuery
from queries.repositories import BaseTagQueryRepository


class PostgresTagQueryRepository(BaseTagQueryRepository):
    async def get_all(self) -> list[TagQuery]:
        async with get_db_session() as session:
            sql = select(TagQueryModel).options(selectinload(TagQueryModel.division))
            result = (await session.scalars(sql)).all()

            return [TagQueryFactory.orm_to_domain(tag_query) for tag_query in result]
