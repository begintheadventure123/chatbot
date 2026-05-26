from backend.core.contracts import ConversationState, PlannedAction, QueryUnderstanding, Route


class IntentPlanner:
    """Builds a typed action plan.

    Structured facts are preferred. Semantic retrieval is auxiliary and must not
    override structured counts/aggregations.
    """

    ACTION_BY_QUESTION_TYPE = {
        "count": "count_records",
        "count_and_summary": "count_and_summarize_records",
        "list": "list_records",
        "latest": "latest_record",
        "top_country": "rank_records",
        "top_countries": "rank_records",
        "compare": "compare_records",
        "summary": "summarize_records",
        "trend": "trend_records",
        "semantic_search": "semantic_search",
        "map_followup": "show_pending_map_results",
        "analytics": "analytics_query",
    }

    def plan(self, route: Route, understanding: QueryUnderstanding, state: ConversationState) -> PlannedAction:
        if route == Route.CHITCHAT:
            return PlannedAction(type="chitchat_response", route=route, question_type=understanding.question_type)
        if route in {Route.OUT_OF_SCOPE, Route.UNSUPPORTED}:
            return PlannedAction(
                type="unsupported_response",
                route=route,
                question_type=understanding.question_type,
                unsupported_reason=understanding.unsupported_reason,
            )
        action_type = self.ACTION_BY_QUESTION_TYPE.get(understanding.question_type, "answer_with_tools")
        return PlannedAction(
            type=action_type,
            route=route,
            question_type=understanding.question_type,
            requires_structured=route in {Route.STRUCTURED, Route.MIXED},
            requires_semantic=route in {Route.SEMANTIC, Route.MIXED},
            tool_names=self._tool_names(route, action_type),
            analytics_plan=understanding.filters.get("_analytics_plan", {}),
        )

    def _tool_names(self, route: Route, action_type: str) -> list[str]:
        tools = []
        if route in {Route.STRUCTURED, Route.MIXED}:
            tools.append("structured_query")
        if route in {Route.SEMANTIC, Route.MIXED}:
            tools.append("semantic_search")
        if action_type == "show_pending_map_results":
            tools.append("map_result_builder")
        return tools
