__all__ = ["GazpromNeftZakupkiScrapper"]


import asyncio
import re
from datetime import datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from infrastructure.nlp import get_ner_extractor
from infrastructure.scrappers.base import BaseScrapper
from infrastructure.scrappers.endpoints import ScrapperEndpoint
from queries.entities import Tender

# карточка тендера на странице листинга
_TENDER_CARD_CLASS = "purchase-container"
# ссылка на детальную страницу тендера внутри карточки
_TENDER_LINK_CLASS = "purchase-number"
# заголовок тендера на детальной странице
_TENDER_TITLE_CLASS = "tender-title"

# лейблы полей на детальной странице тендера, по которым ищутся NER-сущности/даты рядом
_ORGANIZER_LABEL = "Организатор:"
_CITY_LABEL = "работ/услуг:"
_DEADLINE_LABEL = "Дата и время окончания приёма предложений:"

_DATE_RE = re.compile(r"\d{2}\.\d{2}\.\d{4},\s*\d{2}:\d{2}")


class GazpromNeftZakupkiScrapper(BaseScrapper):
    ENDPOINT = ScrapperEndpoint.GAZPROM_NEFT_ZAKUPKI

    async def scrape(self) -> list[Tender]:
        return await self.scrape_item()

    async def scrape_page(self) -> list[str]:
        pages: list[str] = []
        page_number = 1

        while True:
            response = await self.client.get(self.ENDPOINT, params={"PAGE": page_number})
            response.raise_for_status()

            html = response.text
            if _TENDER_CARD_CLASS not in html:
                break

            pages.append(html)
            page_number += 1

        return pages

    async def scrape_item(self) -> list[Tender]:
        tender_urls = [url for page_html in await self.scrape_page() for url in self._extract_tender_urls(page_html)]

        tenders: list[Tender] = []
        for tender_url in tender_urls:
            response = await self.client.get(tender_url)
            response.raise_for_status()

            tender = await self.parse_tender(response.text, platform_url=tender_url)
            if tender is not None:
                tenders.append(tender)

        return tenders

    async def parse_tender(self, html: str, platform_url: str) -> Tender | None:
        soup = BeautifulSoup(html, "lxml")

        title_element = soup.find(class_=_TENDER_TITLE_CLASS)
        if title_element is None:
            return None
        title = title_element.get_text(strip=True)

        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))

        ner = get_ner_extractor()
        entities = await asyncio.to_thread(ner.extract, text)

        company_entity = ner.find_after_label(entities, text, _ORGANIZER_LABEL, "ORG")
        if company_entity is None:
            return None

        city_entity = ner.find_after_label(entities, text, _CITY_LABEL, "LOC")

        return Tender(
            title=title,
            company=company_entity.text,
            city=city_entity.text if city_entity else None,
            description=None,
            estimated_price=None,
            published_at=None,
            application_deadline=self._extract_date_after_label(text, _DEADLINE_LABEL),
            contract_deadline=None,
            summary_deadline=None,
            platform_url=platform_url,
        )

    @staticmethod
    def _extract_date_after_label(text: str, label: str, window: int = 60) -> datetime | None:
        label_match = re.search(re.escape(label), text)
        if label_match is None:
            return None

        date_match = _DATE_RE.search(text, label_match.end(), label_match.end() + window)
        if date_match is None:
            return None

        return datetime.strptime(date_match.group(), "%d.%m.%Y, %H:%M")

    def _extract_tender_urls(self, page_html: str) -> list[str]:
        soup = BeautifulSoup(page_html, "lxml")

        urls = []
        for card in soup.find_all(class_=_TENDER_CARD_CLASS):
            link = card.find(class_=_TENDER_LINK_CLASS)
            anchor = link.find("a", href=True) if link else None
            if anchor:
                urls.append(urljoin(f"{self.ENDPOINT}/", anchor["href"]))

        return urls
