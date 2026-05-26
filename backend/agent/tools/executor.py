import time

from backend.agent.tools.base import Tool
from backend.core.contracts import PlannedAction, QueryUnderstanding, ToolCall


class ToolExecutor:
    """Executes only registered tools from the allowlist."""

    def __init__(self, tools: list[Tool]):
        self.tools = {tool.name: tool for tool in tools}

    def execute(self, plan: PlannedAction, understanding: QueryUnderstanding, context: dict) -> list[ToolCall]:
        calls: list[ToolCall] = []
        for name in plan.tool_names:
            tool = self.tools.get(name)
            if not tool:
                calls.append(ToolCall(tool_name=name, route=plan.route, error="tool_not_registered"))
                continue
            started = time.perf_counter()
            try:
                output = tool.run(understanding, context)
                calls.append(
                    ToolCall(
                        tool_name=name,
                        route=plan.route,
                        input={"question_type": understanding.question_type, "filters": understanding.filters},
                        output=output,
                        elapsed_ms=(time.perf_counter() - started) * 1000,
                    )
                )
            except Exception as exc:
                calls.append(
                    ToolCall(
                        tool_name=name,
                        route=plan.route,
                        input={"question_type": understanding.question_type, "filters": understanding.filters},
                        elapsed_ms=(time.perf_counter() - started) * 1000,
                        error=str(exc),
                    )
                )
        return calls
