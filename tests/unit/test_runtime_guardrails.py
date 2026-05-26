from backend.api.dependencies import get_runtime
from backend.core.contracts import ChatRequest, Message, RequestMetadata


def ask(content: str, session_id: str = "test"):
    runtime = get_runtime()
    return runtime.handle(ChatRequest(session_id=session_id, messages=[Message(role="user", content=content)], metadata=RequestMetadata()))


def test_greeting_is_chitchat():
    response = ask("Hi", "greeting")

    assert response.metadata.route_used == "chitchat"
    assert "help" in response.answer.lower()


def test_out_of_scope_is_not_rewritten_by_stale_context():
    runtime = get_runtime()
    session_id = "stale-context"
    runtime.handle(
        ChatRequest(
            session_id=session_id,
            messages=[Message(role="user", content="Which country has the most pistol related events in 2025?")],
            metadata=RequestMetadata(),
        )
    )

    response = runtime.handle(
        ChatRequest(
            session_id=session_id,
            messages=[Message(role="user", content="weather in New York")],
            metadata=RequestMetadata(),
        )
    )

    assert response.metadata.route_used == "out_of_scope"


def test_structured_question_routes_to_structured():
    response = ask("How many incidents are there in Brazil in 2026?", "structured")

    assert response.metadata.route_used == "structured"
