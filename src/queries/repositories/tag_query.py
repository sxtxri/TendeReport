__all__ = ["BaseTagQueryRepository"]

from queries.entities import TagQuery
from queries.repositories.base import BaseRepository


class BaseTagQueryRepository(BaseRepository):
    async def get_all(self) -> list[TagQuery]:
        raise NotImplementedError
