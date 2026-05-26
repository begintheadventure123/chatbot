import pytest

from backend.agent.policy.gate import ScopePolicyGate
from backend.core.contracts import QueryUnderstanding, RequestMetadata
from backend.core.errors import UnauthorizedScopeError


def test_scope_gate_rejects_unpermitted_country():
    gate = ScopePolicyGate()
    understanding = QueryUnderstanding(
        original_query="q",
        normalized_query="q",
        scope="in_scope",
        filters={"country": "Brazil"},
    )

    with pytest.raises(UnauthorizedScopeError):
        gate.enforce(understanding, RequestMetadata(permitted_scopes=["Mexico"]))
