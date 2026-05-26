from backend.core.contracts import QueryUnderstanding, Route


class RouteDecisionService:
    def decide(self, understanding: QueryUnderstanding) -> Route:
        if understanding.question_type in {"greeting", "thanks", "help", "acknowledgement", "empty"}:
            return Route.CHITCHAT
        if understanding.scope == "out_of_scope":
            return Route.OUT_OF_SCOPE
        if understanding.unsupported_data_fields:
            return Route.UNSUPPORTED
        if understanding.question_type == "semantic_search":
            return Route.SEMANTIC
        if understanding.question_type == "count_and_summary":
            return Route.MIXED
        if understanding.question_type in {
            "count",
            "top_country",
            "top_countries",
            "latest",
            "list",
            "compare",
            "summary",
            "trend",
            "analytics",
            "map_followup",
        }:
            return Route.STRUCTURED
        if understanding.scope == "in_scope":
            return Route.UNSUPPORTED
        return Route.OUT_OF_SCOPE
