import csv
from pathlib import Path
from typing import Iterator

from .base import BaseParser, ContentItem


class LinkedInParser(BaseParser):
    def can_handle(self, filename: str) -> bool:
        return filename.lower().endswith(".csv")

    def parse(self, source: Path) -> Iterator[ContentItem]:
        with source.open(newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                content = (
                    row.get("ShareCommentary")
                    or row.get("share_commentary")
                    or row.get("Post Content")
                    or ""
                ).strip()
                if not content:
                    continue
                date = (
                    row.get("Date")
                    or row.get("date")
                    or row.get("Published Date")
                    or ""
                ).strip()
                url = (
                    row.get("PostLink")
                    or row.get("post_link")
                    or row.get("URL")
                    or None
                )
                yield ContentItem(
                    content=content,
                    platform="linkedin",
                    content_type="post",
                    date=date,
                    url=url,
                )
