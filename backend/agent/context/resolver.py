import re

from backend.core.contracts import ConversationState, QueryUnderstanding


class ContextResolver:
    """Resolves follow-up turns without allowing stale context to override guardrails."""

    FOLLOWUP_PATTERN = re.compile(
        r"\b(it|that|those|them|one|ones|same|next|previous|another|first|second|third|fourth|"
        r"fifth|worst|best|most|least|\d+(?:st|nd|rd|th))\b"
    )

    def resolve(
        self,
        understanding: QueryUnderstanding,
        state: ConversationState,
        prior_user_queries: list[str],
    ) -> QueryUnderstanding:
        if self._must_not_contextualize(understanding):
            return understanding
        if not state.last_filters and not state.last_question_type:
            return understanding
        if not self._looks_like_followup(understanding):
            return understanding

        merged = understanding.model_copy(deep=True)
        merged.filters = {**state.last_filters, **understanding.filters}
        if understanding.question_type == "unknown" and state.last_question_type:
            merged.question_type = state.last_question_type
            merged.unsupported_reason = None
        merged.context_resolved = True
        merged.context_source = "conversation_state"
        merged.resolved_query = self._resolved_query(merged)
        return merged

    def _must_not_contextualize(self, understanding: QueryUnderstanding) -> bool:
        return understanding.scope == "out_of_scope" or understanding.question_type in {
            "greeting",
            "thanks",
            "help",
            "acknowledgement",
            "empty",
        }

    def _looks_like_followup(self, understanding: QueryUnderstanding) -> bool:
        text = understanding.normalized_query
        if text.startswith(("and ", "what about", "how about", "then ", "now ")):
            return True
        return len(text.split()) <= 8 and bool(self.FOLLOWUP_PATTERN.search(text))

    def _resolved_query(self, understanding: QueryUnderstanding) -> str:
        filters = ", ".join(f"{key}={value}" for key, value in understanding.filters.items() if value)
        return f"{understanding.question_type}: {filters}" if filters else understanding.question_type
