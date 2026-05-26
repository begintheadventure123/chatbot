from typing import Any

from backend.agent.tools.base import Tool
from backend.core.contracts import QueryUnderstanding
from backend.data.postgres.repository import StructuredIncidentRepository


class StructuredQueryTool(Tool):
    name = "structured_query"

    def __init__(self, repository: StructuredIncidentRepository):
        self.repository = repository

    def run(self, understanding: QueryUnderstanding, context: dict[str, Any]) -> dict[str, Any]:
        if understanding.question_type in {"top_country", "top_countries"}:
            return self.repository.rank_by_country(understanding.filters, limit=max(int(understanding.filters.get("rank") or 1), 1))
        if understanding.question_type == "latest":
            result = self.repository.latest(understanding.filters)
        else:
            result = self.repository.count(understanding.filters)
        result["data_as_of"] = self.repository.data_as_of()
        return result


class SemanticSearchTool(Tool):
    name = "semantic_search"

    def run(self, understanding: QueryUnderstanding, context: dict[str, Any]) -> dict[str, Any]:
        # Placeholder: production implementation should embed the resolved query
        # and call the Qdrant repository. This scaffold preserves the boundary.
        return {
            "rows": [],
            "facts": {"semantic_search": "not_configured"},
            "result_count": 0,
            "citations": [],
        }


class MapResultBuilderTool(Tool):
    name = "map_result_builder"

    def run(self, understanding: QueryUnderstanding, context: dict[str, Any]) -> dict[str, Any]:
        state = context.get("state")
        pending = getattr(state, "pending_action", None)
        if pending and pending.type == "show_on_map":
            return {
                "result_ids": pending.result_ids,
                "map_followup": {"mode": pending.metadata.get("mode", "all"), "result_count": pending.result_count},
            }
        return {"result_ids": [], "map_followup": {"error": "no_pending_map_scope"}}
