from contextlib import contextmanager


@contextmanager
def trace_span(name: str, trace_id: str, metadata: dict | None = None):
    # Placeholder for LangSmith/OpenTelemetry integration.
    yield {"name": name, "trace_id": trace_id, "metadata": metadata or {}}
