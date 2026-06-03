import json
from pathlib import Path
from typing import Iterator

from .base import BaseParser, ContentItem


class InstagramParser(BaseParser):
    def can_handle(self, filename: str) -> bool:
        name = filename.lower()
        return name.endswith(".json") and ("instagram" in name or "insta" in name)

    def parse(self, source: Path) -> Iterator[ContentItem]:
        data = json.loads(source.read_text(encoding="utf-8"))
        posts = data.get("posts", data) if isinstance(data, dict) else data
        if isinstance(posts, list):
            for post in posts:
                content = (post.get("caption") or post.get("text") or "").strip()
                if not content:
                    continue
                yield ContentItem(
                    content=content,
                    platform="instagram",
                    content_type="caption",
                    date=post.get("timestamp", ""),
                    url=post.get("permalink"),
                )
