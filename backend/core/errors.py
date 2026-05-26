class ChatbotError(Exception):
    """Base safe chatbot exception."""


class UnauthorizedScopeError(ChatbotError):
    """Raised when a user is not allowed to access the requested data scope."""


class UnsupportedQuestionError(ChatbotError):
    """Raised when a question is related but unsupported."""


class ToolExecutionError(ChatbotError):
    """Raised when an allowed tool fails safely."""


class DependencyUnavailableError(ChatbotError):
    """Raised when Postgres, Qdrant, Redis, LLM, or another dependency is unavailable."""
