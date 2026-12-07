import asyncio
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock

import pytest

from scpipy.server import Server


@pytest.mark.asyncio
async def test_bind_failure_preserves_error_and_exits_lifespan(
    monkeypatch: pytest.MonkeyPatch,
):
    events = []

    @asynccontextmanager
    async def lifespan(server: Server):
        events.append('startup')
        yield
        events.append('shutdown')

    bind_error = OSError('address in use')
    monkeypatch.setattr(
        asyncio,
        'start_server',
        AsyncMock(side_effect=bind_error),
    )
    server = Server('127.0.0.1', 0, lifespan=lifespan)

    errors = await asyncio.gather(server._listen(), return_exceptions=True)

    assert errors[0] is bind_error
    assert events == ['startup', 'shutdown']
