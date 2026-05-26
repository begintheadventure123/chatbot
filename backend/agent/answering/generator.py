from backend.core.contracts import EvidenceBundle, QueryUnderstanding, Route


class AnswerGenerator:
    """Deterministic-first answer generation.

    LLM summarization can be added for narrative/summary paths, but factual
    answers should be grounded in structured evidence.
    """

    def generate(self, understanding: QueryUnderstanding, evidence: EvidenceBundle) -> str:
        if evidence.route == Route.CHITCHAT:
            return self._chitchat(understanding)
        if evidence.route == Route.OUT_OF_SCOPE:
            return (
                "Your question appears to be outside the supported scope. "
                "Please ask a question about the dashboard data."
            )
        if evidence.route == Route.UNSUPPORTED:
            return (
                "I can't answer this accurately with the currently supported data fields. "
                f"{understanding.unsupported_reason or 'Please ask for counts, rankings, trends, lists, summaries, or map-ready result scopes.'}"
            )
        if understanding.question_type in {"top_country", "top_countries"}:
            selected = evidence.facts.get("selected")
            if selected:
                return f"{selected['group_value']} had the highest matching count with {selected['incident_count']:,} records."
        if understanding.question_type == "latest":
            latest = evidence.facts.get("latest")
            if latest:
                return f"The latest matching record was on {latest.get('incident_date')}: {latest.get('incident_headline')}."
        if evidence.route == Route.SEMANTIC:
            if not evidence.semantic_rows:
                return "I could not find semantically relevant examples from the configured vector index."
            return f"I found {len(evidence.semantic_rows)} semantically relevant examples."
        return f"There are {evidence.result_count:,} matching records."

    def _chitchat(self, understanding: QueryUnderstanding) -> str:
        if understanding.question_type == "empty":
            return "Please enter a dashboard question."
        if understanding.question_type == "thanks":
            return "You're welcome. Ask me a dashboard question when you're ready."
        if understanding.question_type == "acknowledgement":
            return "Okay. Ask me a dashboard question when you're ready."
        if understanding.question_type == "help":
            return "I can answer counts, rankings, trends, latest records, summaries, semantic examples, and map-ready result questions."
        return "Hi. I can help answer questions about dashboard data."
