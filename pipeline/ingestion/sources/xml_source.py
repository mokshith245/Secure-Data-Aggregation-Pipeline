"""XML data source for ingesting transaction records from XML files."""

import asyncio
import xml.etree.ElementTree as ET
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class XMLSource(BaseSource):
    """Reads transaction data from an XML file, including nested customer info."""

    def __init__(self, file_path: Path):
        super().__init__(name="xml_transactions", source_type="xml")
        self.file_path = Path(file_path)

    @staticmethod
    def _element_to_dict(element: ET.Element) -> dict:
        """Recursively convert an XML element and its children to a dict."""
        result: dict = {}
        for child in element:
            # If the child has its own children, recurse (e.g. <customer>).
            if len(child):
                result[child.tag] = XMLSource._element_to_dict(child)
            else:
                result[child.tag] = child.text
        return result

    def _parse_xml(self) -> list[dict]:
        """Synchronously parse the XML file and extract transaction elements."""
        tree = ET.parse(self.file_path)
        root = tree.getroot()

        records: list[dict] = []
        for transaction in root.iter("transaction"):
            records.append(self._element_to_dict(transaction))
        return records

    async def fetch(self) -> list[dict]:
        """Parse the XML file in a thread executor and return wrapped records."""
        raw_transactions = await asyncio.to_thread(self._parse_xml)
        return [
            self.make_record(data=txn, record_id=txn.get("id"))
            for txn in raw_transactions
        ]
