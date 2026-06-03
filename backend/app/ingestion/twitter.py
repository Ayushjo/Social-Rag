import json
from pathlib import Path
from typing import Iterator

from .base import BaseParser, ContentItem


class TwitterParser(BaseParser):
    def can_handle(self, filename: str) -> bool:
        name = filename.lower()
        return name.endswith(".json") and ("twitter" in name or "tweet" in name)

    def parse(self, source: Path) -> Iterator[ContentItem]:
        data = json.loads(source.read_text(encoding="utf-8"))
        tweets = data if isinstance(data, list) else data.get("tweets", [])
        for tweet in tweets:
            content = (tweet.get("full_text") or tweet.get("text") or "").strip()
            if not content:
                continue
            yield ContentItem(
                content=content,
                platform="twitter",
                content_type="tweet",
                date=tweet.get("created_at", ""),
                url=f"https://twitter.com/i/web/status/{tweet.get('id_str', '')}",
                metadata={"id": tweet.get("id_str", "")},
            )
