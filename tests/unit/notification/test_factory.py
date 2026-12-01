import pytest

from infrastructure.notification.clients.fake import FakeNotificationClient
from infrastructure.notification.clients.vk import VkNotificationClient
from infrastructure.notification.enums import NotificationClientType
from infrastructure.notification.factory import NotificationClientFactory


@pytest.fixture(autouse=True)
def clear_factory_cache():
    NotificationClientFactory.build.cache_clear()
    yield
    NotificationClientFactory.build.cache_clear()


class TestNotificationClientFactory:
    def test_build_returns_fake_client_by_default(self, mocker):
        mocker.patch("infrastructure.notification.factory.settings.notification.CLIENT", NotificationClientType.FAKE)

        client = NotificationClientFactory.build()

        assert isinstance(client, FakeNotificationClient)

    def test_build_returns_vk_client_when_configured(self, mocker):
        mocker.patch("infrastructure.notification.factory.settings.notification.CLIENT", NotificationClientType.VK)
        mocker.patch("infrastructure.notification.factory.settings.notification.VK_TOKEN", "token")
        mocker.patch("infrastructure.notification.factory.settings.notification.VK_PEER_ID", "123")
        mocker.patch("infrastructure.notification.factory.settings.notification.VK_API_VERSION", "5.199")

        client = NotificationClientFactory.build()

        assert isinstance(client, VkNotificationClient)
        assert client._token == "token"
        assert client._peer_id == "123"

    def test_build_falls_back_to_fake_client_on_vk_init_error(self, mocker):
        mocker.patch("infrastructure.notification.factory.settings.notification.CLIENT", NotificationClientType.VK)
        mocker.patch(
            "infrastructure.notification.factory.VkNotificationClient",
            side_effect=Exception("boom"),
        )

        client = NotificationClientFactory.build()

        assert isinstance(client, FakeNotificationClient)

    def test_build_is_cached(self, mocker):
        mocker.patch("infrastructure.notification.factory.settings.notification.CLIENT", NotificationClientType.FAKE)

        first = NotificationClientFactory.build()
        second = NotificationClientFactory.build()

        assert first is second
