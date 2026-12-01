from unittest.mock import AsyncMock

from infrastructure.notification.clients.base import BaseNotificationClient
from infrastructure.notification.errors import NotificationError
from infrastructure.notification.service import NotificationService


class TestNotificationService:
    async def test_send_notification_delegates_to_client(self):
        mock_client = AsyncMock(spec=BaseNotificationClient)
        service = NotificationService(client=mock_client)

        await service.send_notification("Интеграция завершена")

        mock_client.send_message.assert_awaited_once_with("Интеграция завершена")

    async def test_send_notification_swallows_notification_error(self):
        mock_client = AsyncMock(spec=BaseNotificationClient)
        mock_client.send_message.side_effect = NotificationError("boom")
        service = NotificationService(client=mock_client)

        await service.send_notification("Сообщение")

        mock_client.send_message.assert_awaited_once()

    async def test_send_notification_swallows_unexpected_error(self):
        mock_client = AsyncMock(spec=BaseNotificationClient)
        mock_client.send_message.side_effect = RuntimeError("boom")
        service = NotificationService(client=mock_client)

        await service.send_notification("Сообщение")

        mock_client.send_message.assert_awaited_once()
