from backend.core.contracts import Citation, EvidenceBundle, PlannedAction, QueryUnderstanding, Route, ToolCall


class EvidenceBuilder:
    def build(
        self,
        route: Route,
        understanding: QueryUnderstanding,
        plan: PlannedAction,
        tool_calls: list[ToolCall],
    ) -> EvidenceBundle:
        structured = next((call.output for call in tool_calls if call.tool_name == "structured_query" and not call.error), {})
        semantic = next((call.output for call in tool_calls if call.tool_name == "semantic_search" and not call.error), {})
        map_output = next((call.output for call in tool_calls if call.tool_name == "map_result_builder" and not call.error), {})

        rows = structured.get("rows", [])
        semantic_rows = semantic.get("rows", [])
        result_count = structured.get("result_count", len(rows)) if route in {Route.STRUCTURED, Route.MIXED} else len(semantic_rows)
        citations = [Citation.model_validate(item) for item in structured.get("citations", []) + semantic.get("citations", [])]

        return EvidenceBundle(
            route=route,
            question_type=understanding.question_type,
            facts={**structured.get("facts", {}), **semantic.get("facts", {})},
            structured_rows=rows,
            semantic_rows=semantic_rows,
            citations=citations,
            result_count=result_count,
            filters=structured.get("filters", understanding.filters),
            sql_query=structured.get("sql_query"),
            data_as_of=structured.get("data_as_of") or semantic.get("data_as_of"),
            map_result_ids=map_output.get("result_ids", structured.get("map_result_ids", [])),
            map_followup=map_output.get("map_followup", structured.get("map_followup", {})),
        )
