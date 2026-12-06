__all__ = ["BaseScrapper"]

from infrastructure.clients.base_http_client import MonitoredClientMixin
from queries.entities import Tender


class BaseScrapper:
    def __init__(self, client: MonitoredClientMixin):
        self.client = client

    async def scrape(self) -> list[Tender]:
        raise NotImplementedError

    async def scrape_page(self) -> list[str]:
        raise NotImplementedError

    async def scrape_item(self) -> list[Tender]:
        raise NotImplementedError
