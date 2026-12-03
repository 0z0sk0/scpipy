import asyncio

import pytest

from scpipy.server.context import Context
from scpipy.server.dispatcher import Dispatcher
from scpipy.server.routing import Router
from scpipy.shared.errors import DefaultScpiErrors, ScpiException


def power_query(context: Context, channel: str) -> str:
    return channel


@pytest.mark.parametrize('system', ['SYST', 'SYSTEM', 'sYsTeM'])
@pytest.mark.parametrize('ready', ['READ', 'READY', 'read', 'rEaDy'])
def test_dispatch_accepts_exact_short_and_long_forms(system: str, ready: str):
    def ready_query(context: Context) -> int:
        return 1

    router = Router()
    router.add_route('SYSTem:READy?', ready_query)
    dispatcher = Dispatcher(router, '\n')

    response = asyncio.run(
        dispatcher._dispatch(Context(), f'{system}:{ready}?'.encode()),
    )

    assert response == b'1\n'


@pytest.mark.parametrize(
    'command',
    [
        'SYST:READsadfsdfsdfsdf?',
        'SYST:READSADFSDFSDF?',
        'SYST:READout?',
        'SYST:READYY?',
        'SYSTE:READ?',
        'SYSTemExtra:READ?',
        'SYST:REA?',
        '*IDNextra?',
    ],
)
def test_dispatch_rejects_invalid_keyword_without_invoking_handler(
    command: str,
):
    calls: list[Context] = []

    def record(context: Context) -> None:
        calls.append(context)

    router = Router()
    router.add_route('SYSTem:READy?', record)
    router.add_route('*IDN?', record)
    dispatcher = Dispatcher(router, '\n')

    with pytest.raises(ScpiException) as caught:
        asyncio.run(dispatcher._dispatch(Context(), command.encode()))

    assert caught.value.error == DefaultScpiErrors.COMMAND_HEADER_ERROR.value
    assert calls == []


@pytest.mark.parametrize(
    'command',
    [
        'SOUR2:POW?',
        'source2:power?',
        'SoUrCe2:PoWeR:LeVeL?',
        'SOUR2:POW:LEV?',
    ],
)
def test_keyword_matching_preserves_indices_and_optional_nodes(command: str):
    router = Router()
    router.add_route('SOURce<channel>:POWer[:LEVel]?', power_query)
    dispatcher = Dispatcher(router, '\n')

    response = asyncio.run(dispatcher._dispatch(Context(), command.encode()))

    assert response == b'2\n'


@pytest.mark.parametrize(
    'command',
    ['SOURceExtra2:POW?', 'SOUR2:POWerExtra?', 'SOUR2:POW:LEVE?'],
)
def test_dispatch_rejects_invalid_indexed_or_optional_keyword(command: str):
    router = Router()
    router.add_route('SOURce<channel>:POWer[:LEVel]?', power_query)
    dispatcher = Dispatcher(router, '\n')

    with pytest.raises(ScpiException) as caught:
        asyncio.run(dispatcher._dispatch(Context(), command.encode()))

    assert caught.value.error == DefaultScpiErrors.COMMAND_HEADER_ERROR.value


@pytest.mark.parametrize('command', ['SYST:READOUT?', 'system:readout?'])
def test_long_form_selects_correct_route_with_shared_short_form(command: str):
    def ready(context: Context) -> str:
        return 'ready'

    def readout(context: Context) -> str:
        return 'readout'

    router = Router()
    router.add_route('SYSTem:READy?', ready)
    router.add_route('SYSTem:READout?', readout)
    dispatcher = Dispatcher(router, '\n')

    response = asyncio.run(dispatcher._dispatch(Context(), command.encode()))

    assert response == b'readout\n'
