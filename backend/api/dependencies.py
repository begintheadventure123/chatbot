from functools import lru_cache

from backend.agent.answering.generator import AnswerGenerator
from backend.agent.context.resolver import ContextResolver
from backend.agent.evidence.builder import EvidenceBuilder
from backend.agent.orchestration.runtime import ChatbotRuntime
from backend.agent.planning.planner import IntentPlanner
from backend.agent.planning.router import RouteDecisionService
from backend.agent.policy.gate import ScopePolicyGate
from backend.agent.response.composer import ResponseComposer, UIActionBuilder
from backend.agent.state.store import ConversationStateManager, InMemoryConversationStateStore
from backend.agent.tools.executor import ToolExecutor
from backend.agent.verification.verifier import AnswerVerifier
from backend.core.config import Settings, get_settings
from backend.data.postgres.client import PostgresClient
from backend.data.postgres.repository import StructuredIncidentRepository
from backend.domain.salw.tools import MapResultBuilderTool, SemanticSearchTool, StructuredQueryTool
from backend.domain.salw.understanding import SalwQueryUnderstandingService


class NullStructuredRepository:
    def count(self, filters):
        return {"rows": [], "facts": {"count": 0}, "result_count": 0, "filters": filters, "sql_query": None, "map_result_ids": []}

    def latest(self, filters, limit=1):
        return {"rows": [], "facts": {"latest": None}, "result_count": 0, "filters": filters, "sql_query": None}

    def rank_by_country(self, filters, limit=10):
        return {"rows": [], "facts": {"ranking": [], "selected": None}, "result_count": 0, "filters": filters, "sql_query": None, "map_result_ids": []}

    def data_as_of(self):
        return None


def build_structured_repository(settings: Settings):
    try:
        return StructuredIncidentRepository(PostgresClient(settings), settings)
    except Exception:
        return NullStructuredRepository()


@lru_cache(maxsize=1)
def get_runtime() -> ChatbotRuntime:
    settings = get_settings()
    structured_repository = build_structured_repository(settings)
    tools = [
        StructuredQueryTool(structured_repository),
        SemanticSearchTool(),
        MapResultBuilderTool(),
    ]
    return ChatbotRuntime(
        understanding_service=SalwQueryUnderstandingService(),
        state_manager=ConversationStateManager(InMemoryConversationStateStore()),
        context_resolver=ContextResolver(),
        policy_gate=ScopePolicyGate(),
        router=RouteDecisionService(),
        planner=IntentPlanner(),
        tool_executor=ToolExecutor(tools),
        evidence_builder=EvidenceBuilder(),
        answer_generator=AnswerGenerator(),
        verifier=AnswerVerifier(),
        ui_action_builder=UIActionBuilder(),
        response_composer=ResponseComposer(),
        request_max_chars=settings.request_max_chars,
    )
