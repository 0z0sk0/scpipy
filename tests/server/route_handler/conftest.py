import pytest

from scpipy.shared.parser import Parser


@pytest.fixture
def parser():
    return Parser()


@pytest.fixture
def simple_pattern(parser: Parser):
    return parser.parse('SOURce<channel>:POWer<some>')[0]


@pytest.fixture
def variadic_pattern(parser: Parser):
    return parser.parse(
        'SOURce<channel>:POWer<some>[:LEVel][:IMMediate][:AMPLitude] <values>',
    )[0]


@pytest.fixture
def defaults_pattern(parser: Parser):
    return parser.parse(
        'SOURce<channel>:POWer<some>[:LEVel][:IMMediate][:AMPLitude] <value>',
    )[0]
