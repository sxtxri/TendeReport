__all__ = ["TenderIntegrationService"]

import asyncio
from collections import defaultdict

from common.types import DivisionId, DivisionName
from infrastructure.nlp.division_matcher import DivisionMatcher
from infrastructure.notification.service import NotificationService
from infrastructure.scrappers import BaseScrapper
from queries.entities import Tender, TenderDivisionMatch
from queries.repositories import BaseTagQueryRepository, BaseTenderRepository
from utils.async_tools import run_concurrent


class TenderIntegrationService:
    def __init__(
        self,
        tender_repository: BaseTenderRepository,
        scrappers: list[BaseScrapper],
        notification_service: NotificationService,
        tag_query_repository: BaseTagQueryRepository,
    ):
        self._tender_repository = tender_repository
        self._scrappers = scrappers
        self._notification_service = notification_service
        self._tag_query_repository = tag_query_repository
        self._division_matcher: DivisionMatcher | None = None
        self._division_names: dict[DivisionId, DivisionName] = {}

    async def integrate(self) -> None:
        await self._tender_repository.mark_all_need_deleted()
        await self._integrate()
        await self._tender_repository.delete_all_need_deleted()
        await self._notification_service.send_notification(
            "Интеграция данных по тендерам успешно завершена"
        )

    async def _integrate(self) -> None:
        results = await run_concurrent(*(scrapper.scrape() for scrapper in self._scrappers))

        tenders = [tender for scrapped_tenders in results for tender in scrapped_tenders]
        matched_tenders = [tender for tender in tenders if await self._assign_divisions(tender)]

        if matched_tenders:
            await self._tender_repository.create_tenders(matched_tenders)

    async def _assign_divisions(self, tender: Tender) -> bool:
        division_matcher = await self._get_division_matcher()

        match_text = f"{tender.title} {tender.description or ''}".strip()
        matches = await asyncio.to_thread(division_matcher.match, match_text)
        if not matches:
            return False

        tender.divisions = [
            TenderDivisionMatch(
                division_id=division_id,
                division_name=self._division_names[division_id],
                scoring=round(score * 100),
            )
            for division_id, score in matches
        ]
        return True

    async def _get_division_matcher(self) -> DivisionMatcher:
        # строится лениво внутри уже работающего event loop (а не в bootstrap-фабрике),
        # т.к. требует похода в БД — отдельный asyncio.run() для этого ломает пул
        # соединений SQLAlchemy, который привязывается к loop'у первого использования
        if self._division_matcher is None:
            tag_queries = await self._tag_query_repository.get_all()

            tags_by_division: dict[DivisionId, list[str]] = defaultdict(list)
            for tag_query in tag_queries:
                tags_by_division[tag_query.division_id].extend(tag_query.tags)
                self._division_names[tag_query.division_id] = tag_query.division_name

            self._division_matcher = await asyncio.to_thread(DivisionMatcher, tags_by_division=tags_by_division)

        return self._division_matcher
