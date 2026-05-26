from typing import Any

from qdrant_client import QdrantClient

from backend.core.config import Settings


class SemanticIncidentRepository:
    def __init__(self, settings: Settings, client: QdrantClient | None = None):
        self.settings = settings
        self.collection = settings.semantic_collection
        self.client = client or QdrantClient(
            url=settings.qdrant_url,
            port=settings.qdrant_port,
            api_key=settings.qdrant_api_key,
        )

    def search(self, query_vector: list[float], limit: int = 10, filters: dict[str, Any] | None = None) -> dict[str, Any]:
        # Filter construction is domain-specific and should be added in the domain package.
        hits = self.client.search(collection_name=self.collection, query_vector=query_vector, limit=limit)
        rows = [{"id": str(hit.id), "score": hit.score, **(hit.payload or {})} for hit in hits]
        return {"rows": rows, "facts": {"semantic_matches": len(rows)}, "result_count": len(rows)}

    def status(self) -> dict[str, Any]:
        info = self.client.get_collection(self.collection)
        return {"collection": self.collection, "points_count": info.points_count, "status": str(info.status)}
