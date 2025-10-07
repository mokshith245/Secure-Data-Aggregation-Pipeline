"""RSS data source for ingesting tech news from RSS/XML feeds."""

import asyncio
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class RSSSource(BaseSource):
    """Reads news items from an RSS XML feed.

    Attempts to use the ``feedparser`` library first; when it is not
    available, falls back to parsing the XML with the standard-library
    ``xml.etree.ElementTree`` module.
    """

    # Patterns used to extract structured data embedded in description text.
    _IMPACT_RE = re.compile(r"Impact\s+score:\s*([\d.]+)", re.IGNORECASE)
    _SENTIMENT_RE = re.compile(r"Sentiment:\s*(\w+)", re.IGNORECASE)

    def __init__(self, file_path: Path, name: str = "rss_tech_news", source_type: str = "rss"):
        super().__init__(name=name, source_type=source_type)
        self.file_path = Path(file_path)

    @classmethod
    def _extract_impact_score(cls, text: str) -> float | None:
        """Parse 'Impact score: X.X' from *text*, returning a float or None."""
        match = cls._IMPACT_RE.search(text)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                return None
        return None

    @classmethod
    def _extract_sentiment(cls, text: str) -> str | None:
        """Parse 'Sentiment: word' from *text*, returning the word or None."""
        match = cls._SENTIMENT_RE.search(text)
        return match.group(1).lower() if match else None

    def _parse_with_feedparser(self) -> list[dict]:
        """Parse the RSS feed using the feedparser library."""
        import feedparser  # type: ignore[import-untyped]

        feed = feedparser.parse(str(self.file_path))
        records: list[dict] = []
        for entry in feed.entries:
            description = getattr(entry, "description", "") or ""
            record: dict = {
                "title": getattr(entry, "title", None),
                "description": description,
                "pubDate": getattr(entry, "published", None),
                "link": getattr(entry, "link", None),
                "category": (
                    entry.tags[0].term
                    if getattr(entry, "tags", None)
                    else None
                ),
                "impact_score": self._extract_impact_score(description),
                "sentiment": self._extract_sentiment(description),
            }
            records.append(record)
        return records

    def _parse_with_etree(self) -> list[dict]:
        """Parse the RSS feed using the standard-library ElementTree parser."""
        tree = ET.parse(self.file_path)
        root = tree.getroot()

        records: list[dict] = []
        for item in root.iter("item"):
            description = (item.findtext("description") or "")
            record: dict = {
                "title": item.findtext("title"),
                "description": description,
                "pubDate": item.findtext("pubDate"),
                "link": item.findtext("link"),
                "category": item.findtext("category"),
                "impact_score": self._extract_impact_score(description),
                "sentiment": self._extract_sentiment(description),
            }
            records.append(record)
        return records

    def _parse_rss(self) -> list[dict]:
        """Read and parse the RSS XML file, trying feedparser first."""
        try:
            return self._parse_with_feedparser()
        except ImportError:
            return self._parse_with_etree()

    async def fetch(self) -> list[dict]:
        """Parse the RSS feed in a thread executor and return wrapped records."""
        raw_items = await asyncio.to_thread(self._parse_rss)
        return [
            self.make_record(data=item, record_id=item.get("link"))
            for item in raw_items
        ]
