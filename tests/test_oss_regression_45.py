import asyncio

from scpipy.server.context import Context
from scpipy.server.dispatcher import Dispatcher
from scpipy.server.routing import Router
from scpipy.shared.errors import DefaultScpiErrors, ScpiException


def test_malformed_headers_do_not_read_the_error_queue():
    calls = []

    def read_error(context: Context) -> str:
        calls.append(context)
        return 'ok'

    router = Router()
    router.add_route('SYSTem:ERRor[:NEXT]?', read_error)
    dispatcher = Dispatcher(router, '\n')
    context = Context()

    for valid in (b':SYST:ERR?', b'SYST:ERR:NEXT?'):
        assert asyncio.run(dispatcher._dispatch(context, valid)) == b'ok\n'

    calls.clear()
    errors = []
    malformed = (b'SYST::ERR?', b'SYST:ERR:?', b'SYST:ERR[:NEXT]?', b'::SYST:ERR?')
    for header in malformed:
        try:
            asyncio.run(dispatcher._dispatch(context, header))
        except ScpiException as exc:
            errors.append(exc.error)

    assert calls == []
    assert errors == [DefaultScpiErrors.SYNTAX_ERROR.value] * len(malformed)
