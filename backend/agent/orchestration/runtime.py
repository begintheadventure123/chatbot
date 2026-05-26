import uuid

from backend.agent.answering.generator import AnswerGenerator
from backend.agent.context.resolver import ContextResolver
from backend.agent.evidence.builder import EvidenceBuilder
from backend.agent.planning.planner import IntentPlanner
from backend.agent.planning.router import RouteDecisionService
from backend.agent.policy.gate import ScopePolicyGate
from backend.agent.response.composer import ResponseComposer, UIActionBuilder
from backend.agent.state.store import ConversationStateManager
from backend.agent.tools.executor import ToolExecutor
from backend.agent.verification.verifier import AnswerVerifier
from backend.core.contracts import ChatRequest, ChatResponse, EvidenceBundle, QueryUnderstanding, Route, RuntimeTrace
from backend.core.errors import ChatbotError
from backend.core.security import enforce_request_size


class ChatbotRuntime:
    """Request-time chatbot runtime.

    Flow:
    User message -> API -> state -> context -> policy -> planning -> tools ->
    evidence -> answer -> verify -> response compose.
    """

    def __init__(
        self,
        understanding_service,
        state_manager: ConversationStateManager,
        context_resolver: ContextResolver,
        policy_gate: ScopePolicyGate,
        router: RouteDecisionService,
        planner: IntentPlanner,
        tool_executor: ToolExecutor,
        evidence_builder: EvidenceBuilder,
        answer_generator: AnswerGenerator,
        verifier: AnswerVerifier,
        ui_action_builder: UIActionBuilder,
        response_composer: ResponseComposer,
        request_max_chars: int = 8000,
    ):
        self.understanding_service = understanding_service
        self.state_manager = state_manager
        self.context_resolver = context_resolver
        self.policy_gate = policy_gate
        self.router = router
        self.planner = planner
        self.tool_executor = tool_executor
        self.evidence_builder = evidence_builder
        self.answer_generator = answer_generator
        self.verifier = verifier
        self.ui_action_builder = ui_action_builder
        self.response_composer = response_composer
        self.request_max_chars = request_max_chars

    def handle(self, request: ChatRequest) -> ChatResponse:
        session_id = request.session_id or str(uuid.uuid4())
        trace = RuntimeTrace(trace_id=str(uuid.uuid4()))
        enforce_request_size(request.messages, self.request_max_chars)
        state = self.state_manager.load(session_id, request.metadata.conversation_state)
        user_messages = [message.content for message in request.messages if message.role == "user"]
        if not user_messages:
            return self._safe_response(session_id, "Please provide a question.", trace, state)

        try:
            latest_query = user_messages[-1]
            understanding = self.understanding_service.understand(latest_query)
            understanding = self.context_resolver.resolve(understanding, state, user_messages[:-1])
            understanding = self.policy_gate.enforce(understanding, request.metadata)
            route = self.router.decide(understanding)
            trace.route = route
            trace.resolved_query = understanding.resolved_query or understanding.original_query
            plan = self.planner.plan(route, understanding, state)
            trace.planned_action = plan
            tool_calls = self.tool_executor.execute(plan, understanding, {"state": state, "metadata": request.metadata})
            trace.tool_calls = tool_calls
            evidence = self.evidence_builder.build(route, understanding, plan, tool_calls)
            if route in {Route.CHITCHAT, Route.OUT_OF_SCOPE, Route.UNSUPPORTED}:
                evidence = EvidenceBundle(route=route, question_type=understanding.question_type, filters=understanding.filters)
            answer = self.answer_generator.generate(understanding, evidence)
            verification = self.verifier.verify(answer, evidence)
            trace.verification = verification
            trace.evidence_summary = {
                "route": route,
                "question_type": understanding.question_type,
                "result_count": evidence.result_count,
                "filters": evidence.filters,
            }
            ui_actions = self.ui_action_builder.build(evidence)
            updated_state = self.state_manager.update_from_turn(state, str(route), understanding, evidence, ui_actions)
            return self.response_composer.compose(session_id, answer, evidence, ui_actions, updated_state, trace)
        except ChatbotError as exc:
            return self._safe_response(session_id, str(exc), trace, state)
        except Exception:
            return self._safe_response(
                session_id,
                "The chatbot encountered an unexpected error. Please try again or rephrase the question.",
                trace,
                state,
            )

    def _safe_response(self, session_id: str, answer: str, trace: RuntimeTrace, state) -> ChatResponse:
        evidence = EvidenceBundle(route=Route.UNSUPPORTED, question_type="error")
        return self.response_composer.compose(session_id, answer, evidence, [], state, trace)
