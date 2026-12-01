from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from common.telemetry import HttpMetricsClientType
from infrastructure.clients.base_http_client import MonitoredClientMixin
from infrastructure.notification.clients.base import BaseNotificationClient
from infrastructure.notification.clients.fake import FakeNotificationClient
from infrastructure.notification.clients.vk import VkNotificationClient
from infrastructure.notification.errors import VkNotificationError


class TestFakeNotificationClient:
    def test_is_base_notification_client(self):
        client = FakeNotificationClient()

        assert isinstance(client, BaseNotificationClient)

    async def test_send_message_logs_and_does_not_raise(self):
        client = FakeNotificationClient()

        await client.send_message("Тестовое сообщение")


class TestVkNotificationClient:
    def test_vk_client_inheritance(self):
        client = VkNotificationClient(token="test_token", peer_id="123456")

        assert isinstance(client, BaseNotificationClient)
        assert isinstance(client, MonitoredClientMixin)
        assert isinstance(client, httpx.AsyncClient)
        assert client._client_type == HttpMetricsClientType.NOTIFICATION

    async def test_send_message_success(self):
        mock_http_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"response": 999}
        mock_response.raise_for_status.return_value = None
        mock_http_client.post.return_value = mock_response

        client = VkNotificationClient(
            token="test_token",
            peer_id=123456,
            api_version="5.199",
            http_client=mock_http_client,
        )

        result = await client.send_message("Привет из интеграции!")

        assert result == {"response": 999}
        mock_http_client.post.assert_awaited_once()

        call_args = mock_http_client.post.await_args
        assert call_args.args[0] == "https://api.vk.com/method/messages.send"

        data = call_args.kwargs["data"]
        assert data["access_token"] == "test_token"
        assert data["peer_id"] == "123456"
        assert data["message"] == "Привет из интеграции!"
        assert data["v"] == "5.199"
        assert "random_id" in data
        assert isinstance(data["random_id"], int)

    async def test_send_message_uses_own_client_when_no_external_client(self):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"response": 1}
        mock_response.raise_for_status.return_value = None

        client = VkNotificationClient(token="test_token", peer_id="123456")
        client.post = AsyncMock(return_value=mock_response)

        await client.send_message("Сообщение")

        client.post.assert_awaited_once()

    async def test_send_message_api_error(self):
        mock_http_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "error": {
                "error_code": 100,
                "error_msg": "One of the parameters specified was missing or invalid: peer_id is undefined",
            }
        }
        mock_response.raise_for_status.return_value = None
        mock_http_client.post.return_value = mock_response

        client = VkNotificationClient(
            token="test_token",
            peer_id="123456",
            http_client=mock_http_client,
        )

        with pytest.raises(VkNotificationError) as exc_info:
            await client.send_message("Привет!")

        assert "100" in str(exc_info.value)
        assert "peer_id is undefined" in str(exc_info.value)

    async def test_send_message_raises_on_bad_status(self):
        mock_http_client = AsyncMock()
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Server error", request=MagicMock(), response=mock_response
        )
        mock_http_client.post.return_value = mock_response

        client = VkNotificationClient(
            token="test_token",
            peer_id="123456",
            http_client=mock_http_client,
        )

        with pytest.raises(httpx.HTTPStatusError):
            await client.send_message("Привет!")
