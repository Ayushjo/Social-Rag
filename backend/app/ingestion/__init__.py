from .base import BaseParser, ContentItem
from .linkedin import LinkedInParser
from .twitter import TwitterParser
from .instagram import InstagramParser

_PARSERS: list[BaseParser] = [LinkedInParser(), TwitterParser(), InstagramParser()]


def get_parser(filename: str) -> BaseParser:
    for p in _PARSERS:
        if p.can_handle(filename):
            return p
    raise ValueError(f"No parser found for file: {filename}")
