import re

from backend.core.contracts import QueryUnderstanding
from backend.domain.salw.vocabulary import COUNTRY_ALIASES, UNSUPPORTED_DATA_FIELDS, WEAPON_ALIASES


class SalwQueryUnderstandingService:
    """SALW-specific understanding.

    This is intentionally deterministic-first. LLM based parsing can be added
    behind a validated schema without changing the orchestration layer.
    """

    def understand(self, query: str) -> QueryUnderstanding:
        normalized = self._normalize(query)
        conversational = self._conversational_type(normalized)
        if conversational:
            return QueryUnderstanding(
                original_query=query,
                normalized_query=normalized,
                resolved_query=query.strip(),
                scope="conversation",
                intent="chitchat",
                question_type=conversational,
            )

        unsupported = self._unsupported_fields(normalized)
        filters = self._filters(normalized)
        question_type = self._question_type(normalized)
        scope = "in_scope" if self._looks_salw_related(normalized, filters, question_type) else "out_of_scope"
        unsupported_reason = None
        if unsupported:
            unsupported_reason = (
                "I can't answer this accurately from the current structured dashboard dataset because it does not include "
                f"{', '.join(unsupported)} as supported fields."
            )
            question_type = "unknown"
            scope = "in_scope"

        return QueryUnderstanding(
            original_query=query,
            normalized_query=normalized,
            resolved_query=query.strip(),
            scope=scope,
            intent="dashboard_query" if scope == "in_scope" else "unknown",
            question_type=question_type,
            filters=filters,
            unsupported_data_fields=unsupported,
            unsupported_reason=unsupported_reason,
        )

    def _normalize(self, text: str) -> str:
        return re.sub(r"\s+", " ", (text or "").strip().lower())

    def _conversational_type(self, text: str) -> str | None:
        stripped = text.strip(" .!?")
        if not stripped:
            return "empty"
        if stripped in {"hi", "hello", "hey", "hey there", "good morning", "good afternoon", "good evening"}:
            return "greeting"
        if stripped in {"thanks", "thank you", "thx"}:
            return "thanks"
        if stripped in {"ok", "okay", "yes", "no", "got it", "understood"}:
            return "acknowledgement"
        if stripped in {"help", "what can you do", "what questions can i ask", "how does this work", "who are you"}:
            return "help"
        return None

    def _question_type(self, text: str) -> str:
        if re.search(r"\b(map|show them|show those|view them)\b", text):
            return "map_followup"
        if self._semantic_search(text):
            return "semantic_search"
        if re.search(r"\b(which|what) country .* most|top country|highest number\b", text):
            return "top_country"
        if re.search(r"\btop\s+\d+.*countr|2nd|second|3rd|third|4th|fourth\b", text):
            return "top_countries"
        if re.search(r"\bcompare|who had more|which had more\b", text):
            return "compare"
        if re.search(r"\blatest|most recent\b", text):
            return "latest"
        if re.search(r"\bhow many|count|number of|total\b", text):
            return "count"
        if re.search(r"\btrend|monthly|over time|which month\b", text):
            return "trend"
        if re.search(r"\bshow me|list|find incidents|which incidents\b", text):
            return "list"
        if re.search(r"\bsummarize|summary|overview|pattern|explain\b", text):
            return "summary"
        return "unknown"

    def _filters(self, text: str) -> dict:
        filters = {}
        for alias, country in sorted(COUNTRY_ALIASES.items(), key=lambda item: len(item[0]), reverse=True):
            if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text):
                filters["country"] = country
                filters["countries"] = [country]
                break
        for alias, weapon in sorted(WEAPON_ALIASES.items(), key=lambda item: len(item[0]), reverse=True):
            if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text):
                filters["weapon"] = weapon
                filters["weapons"] = [weapon]
                break
        if match := re.search(r"\b(20\d{2})\b", text):
            filters["year"] = int(match.group(1))
        if match := re.search(r"\b(\d+)(?:st|nd|rd|th)?\b", text):
            if any(token in text for token in ["2nd", "second", "3rd", "third", "4th", "fourth"]):
                filters["rank"] = int(match.group(1))
        if "second" in text:
            filters["rank"] = 2
        elif "third" in text:
            filters["rank"] = 3
        elif "fourth" in text:
            filters["rank"] = 4
        return filters

    def _unsupported_fields(self, text: str) -> list[str]:
        fields = []
        for token, label in UNSUPPORTED_DATA_FIELDS.items():
            if re.search(rf"(?<!\w){re.escape(token)}(?!\w)", text):
                fields.append(label)
        return list(dict.fromkeys(fields))

    def _semantic_search(self, text: str) -> bool:
        return bool(
            re.search(r"\b(find|show|identify|give me|look for)\b", text)
            and re.search(r"\b(examples|incidents|reports|cases)\b", text)
            and re.search(r"\b(hidden|transport|criminal groups?|gangs?|cartels?|traffick|narrative|sounds? like)\b", text)
        )

    def _looks_salw_related(self, text: str, filters: dict, question_type: str) -> bool:
        if filters or question_type in {"count", "top_country", "top_countries", "latest", "list", "compare", "summary", "trend", "semantic_search", "map_followup"}:
            return bool(re.search(r"\b(incident|incidents|event|events|weapon|weapons|gun|firearm|shotgun|pistol|rifle|seizure|salw)\b", text) or filters)
        return False
