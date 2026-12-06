from unittest.mock import AsyncMock

from integration.lock import _INTEGRATION_LOCK_KEY, _LOCK_TTL_SECONDS, finish_integration, try_start_integration


class TestTryStartIntegration:
    async def test_returns_true_when_lock_acquired(self, mocker):
        mock_client = AsyncMock()
        mock_client.set.return_value = True
        mocker.patch("integration.lock.get_redis_client", return_value=mock_client)

        result = await try_start_integration()

        assert result is True
        mock_client.set.assert_awaited_once_with(_INTEGRATION_LOCK_KEY, "1", nx=True, ex=_LOCK_TTL_SECONDS)
        mock_client.aclose.assert_awaited_once()

    async def test_returns_false_when_already_locked(self, mocker):
        mock_client = AsyncMock()
        mock_client.set.return_value = None
        mocker.patch("integration.lock.get_redis_client", return_value=mock_client)

        result = await try_start_integration()

        assert result is False
        mock_client.aclose.assert_awaited_once()

    async def test_closes_client_even_on_error(self, mocker):
        mock_client = AsyncMock()
        mock_client.set.side_effect = RuntimeError("boom")
        mocker.patch("integration.lock.get_redis_client", return_value=mock_client)

        try:
            await try_start_integration()
        except RuntimeError:
            pass

        mock_client.aclose.assert_awaited_once()


class TestFinishIntegration:
    async def test_deletes_lock_key(self, mocker):
        mock_client = AsyncMock()
        mocker.patch("integration.lock.get_redis_client", return_value=mock_client)

        await finish_integration()

        mock_client.delete.assert_awaited_once_with(_INTEGRATION_LOCK_KEY)
        mock_client.aclose.assert_awaited_once()
