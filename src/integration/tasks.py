__all__ = ["integrate_tenders_task"]

import asyncio

from integration.bootstrap import get_tender_integration_service
from integration.lock import finish_integration
from worker import celery_app


async def _run_integration() -> None:
    service = get_tender_integration_service()
    try:
        await service.integrate()
    finally:
        await finish_integration()


@celery_app.task(name="integration.integrate_tenders")
def integrate_tenders_task() -> None:
    asyncio.run(_run_integration())
