"""GraphQL data source for ingesting user data from a simulated GraphQL endpoint."""

import asyncio
import json
from pathlib import Path

from pipeline.ingestion.base_source import BaseSource


class GraphQLSource(BaseSource):
    """Simulates a GraphQL API query that returns user records.

    In production this would issue a real GraphQL query against a remote
    endpoint.  For simulation purposes it reads the response payload
    from a JSON file and introduces a small delay to mimic network
    round-trip time.
    """

    #: Simulated network delay (seconds) for the GraphQL query.
    QUERY_DELAY: float = 0.05

    def __init__(self, file_path: Path, name: str = "graphql_users", source_type: str = "graphql"):
        super().__init__(name=name, source_type=source_type)
        self.file_path = Path(file_path)

    def _read_graphql_response(self) -> list[dict]:
        """Synchronously read the simulated GraphQL response JSON file."""
        with open(self.file_path, encoding="utf-8") as fh:
            data = json.load(fh)
        if not isinstance(data, list):
            raise ValueError(
                f"Expected a JSON array in {self.file_path}, "
                f"got {type(data).__name__}"
            )
        return data

    async def fetch(self) -> list[dict]:
        """Simulate executing a GraphQL query and return wrapped user records.

        A short async sleep emulates the network latency of a real
        GraphQL request/response cycle.
        """
        # Simulate network round-trip for the query.
        await asyncio.sleep(self.QUERY_DELAY)

        raw_users = await asyncio.to_thread(self._read_graphql_response)
        return [
            self.make_record(data=user, record_id=user.get("user_id"))
            for user in raw_users
        ]
