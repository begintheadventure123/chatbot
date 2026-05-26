from collections.abc import Iterable


SENSITIVE_KEYS = {
    "api_key",
    "apikey",
    "password",
    "secret",
    "token",
    "authorization",
    "openai_api_key",
    "qclient_api_key",
}


def redact(value):
    if isinstance(value, dict):
        return {key: ("***REDACTED***" if _is_sensitive(key) else redact(item)) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def _is_sensitive(key: str) -> bool:
    lowered = key.lower()
    return any(token in lowered for token in SENSITIVE_KEYS)


def enforce_request_size(messages: Iterable, max_chars: int) -> None:
    total = sum(len(getattr(message, "content", "") or "") for message in messages)
    if total > max_chars:
        raise ValueError(f"Request is too large. Maximum allowed characters: {max_chars}")
