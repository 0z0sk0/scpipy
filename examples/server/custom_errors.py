from scpipy.server import (
    Context,
    MissingPositionalArgsError,
    RouteNotFound,
    Router,
    Server,
    UnexpectedKeywordArgsError,
    UnexpectedPositionalArgsError,
)
from scpipy.shared.ast import Command
from scpipy.shared.errors import ScpiError

HOST = '127.0.0.1'
PORT = 5025

router = Router()


@router.register('SYSTem:READy[:STATe]?')
def syst_ready_handler(context: Context):
    return '1'


def handle_argument_error(
    exc: Exception,
    context: Context,
    command: Command | None,
):
    return ScpiError(-20001, 'Invalid command arguments')


if __name__ == '__main__':
    server = Server(HOST, PORT)
    server.include_router(router)

    for argument_error in (
        MissingPositionalArgsError,
        UnexpectedPositionalArgsError,
        UnexpectedKeywordArgsError,
    ):
        server.add_exception_handler(argument_error, handle_argument_error)

    @server.add_exception_handler(RouteNotFound)
    def unknown_command_error(
        exc: Exception,
        context: Context,
        command: Command | None,
    ):
        return ScpiError(-20002, 'Unknown command')

    server.run()
