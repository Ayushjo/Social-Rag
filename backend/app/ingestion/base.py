from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator
import hashlib


@dataclass
class ContentItem:
    content: str
    platform: str
    content_type: str
    date: str
    url: str | None = None
    metadata: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        return hashlib.sha256(self.content.encode()).hexdigest()


class BaseParser(ABC):
    @abstractmethod
    def parse(self, source: Path) -> Iterator[ContentItem]: ...

    @abstractmethod
    def can_handle(self, filename: str) -> bool: ...
