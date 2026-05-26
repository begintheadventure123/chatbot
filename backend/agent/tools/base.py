from abc import ABC, abstractmethod
from typing import Any

from backend.core.contracts import QueryUnderstanding


class Tool(ABC):
    name: str

    @abstractmethod
    def run(self, understanding: QueryUnderstanding, context: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError
