class LlmClient:
    def complete(self, messages: list[dict]) -> str:
        raise NotImplementedError

    def embed(self, text: str) -> list[float]:
        raise NotImplementedError


class StubLlmClient(LlmClient):
    def complete(self, messages: list[dict]) -> str:
        return ""

    def embed(self, text: str) -> list[float]:
        return []
