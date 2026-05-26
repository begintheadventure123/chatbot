from abc import ABC, abstractmethod

from backend.core.contracts import ConversationState, EvidenceBundle, QueryUnderstanding, UIAction


class ConversationStateStore(ABC):
    @abstractmethod
    def load(self, session_id: str | None, request_state: dict | None = None) -> ConversationState:
        raise NotImplementedError

    @abstractmethod
    def save(self, state: ConversationState) -> None:
        raise NotImplementedError


class InMemoryConversationStateStore(ConversationStateStore):
    def __init__(self):
        self._store: dict[str, ConversationState] = {}

    def load(self, session_id: str | None, request_state: dict | None = None) -> ConversationState:
        if request_state:
            return ConversationState.model_validate({**request_state, "session_id": session_id or request_state.get("session_id", "")})
        if not session_id:
            return ConversationState()
        return self._store.get(session_id, ConversationState(session_id=session_id))

    def save(self, state: ConversationState) -> None:
        if state.session_id:
            self._store[state.session_id] = state


class ConversationStateManager:
    def __init__(self, store: ConversationStateStore):
        self.store = store

    def load(self, session_id: str | None, request_state: dict | None = None) -> ConversationState:
        return self.store.load(session_id, request_state)

    def update_from_turn(
        self,
        state: ConversationState,
        route: str,
        understanding: QueryUnderstanding,
        evidence: EvidenceBundle,
        ui_actions: list[UIAction],
    ) -> ConversationState:
        pending_action = ui_actions[0] if ui_actions else None
        updated = state.model_copy(
            update={
                "turn_count": state.turn_count + 1,
                "last_route": route,
                "last_question_type": understanding.question_type,
                "last_filters": evidence.filters,
                "last_result_count": evidence.result_count,
                "last_result_scope": {
                    "route": route,
                    "question_type": understanding.question_type,
                    "filters": evidence.filters,
                    "facts": evidence.facts,
                    "result_count": evidence.result_count,
                },
                "pending_action": pending_action,
            }
        )
        self.store.save(updated)
        return updated
