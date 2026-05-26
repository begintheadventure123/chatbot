from backend.core.contracts import QueryUnderstanding, RequestMetadata
from backend.core.errors import UnauthorizedScopeError


class ScopePolicyGate:
    """Central place for scope, role, and data-access decisions."""

    def enforce(self, understanding: QueryUnderstanding, metadata: RequestMetadata) -> QueryUnderstanding:
        if metadata.permitted_scopes and understanding.filters.get("country"):
            country = understanding.filters["country"]
            if country not in metadata.permitted_scopes and "all" not in metadata.permitted_scopes:
                raise UnauthorizedScopeError("You are not authorized to access that data scope.")
        return understanding
