from unittest.mock import AsyncMock, MagicMock

from api.v1.tenders.endpoints import integrate_tenders
from common.types import IntegrationStatus


class TestIntegrateTenders:
    async def test_starts_task_when_lock_acquired(self, mocker):
        mocker.patch("api.v1.tenders.endpoints.try_start_integration", AsyncMock(return_value=True))
        mock_task = mocker.patch("api.v1.tenders.endpoints.integrate_tenders_task")
        mock_task.delay = MagicMock()

        response = await integrate_tenders()

        assert response.data == IntegrationStatus.STARTED
        mock_task.delay.assert_called_once()

    async def test_does_not_start_task_when_already_locked(self, mocker):
        mocker.patch("api.v1.tenders.endpoints.try_start_integration", AsyncMock(return_value=False))
        mock_task = mocker.patch("api.v1.tenders.endpoints.integrate_tenders_task")
        mock_task.delay = MagicMock()

        response = await integrate_tenders()

        assert response.data == IntegrationStatus.ALREADY_STARTED
        mock_task.delay.assert_not_called()
