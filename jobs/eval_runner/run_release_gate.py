import argparse
import json
from pathlib import Path

from backend.core.contracts import ChatRequest, Message, RequestMetadata
from backend.api.dependencies import get_runtime


def run_cases(cases_file: Path) -> dict:
    cases = json.loads(cases_file.read_text()) if cases_file.exists() else []
    runtime = get_runtime()
    results = []
    for case in cases:
        response = runtime.handle(
            ChatRequest(
                session_id=f"eval-{case['id']}",
                messages=[Message.model_validate(message) for message in case["messages"]],
                metadata=RequestMetadata(),
            )
        )
        actual_route = str(response.metadata.route_used)
        expected_route = case.get("expected_route")
        passed = actual_route == expected_route
        results.append(
            {
                "id": case["id"],
                "passed": passed,
                "expected_route": expected_route,
                "actual_route": actual_route,
                "answer_excerpt": response.answer[:300],
            }
        )
    failed = [result for result in results if not result["passed"]]
    return {
        "total": len(cases),
        "passed": len(cases) - len(failed),
        "failed": len(failed),
        "cases": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run chatbot release-gate evals.")
    parser.add_argument("--cases-file", default="evals/cases/smoke_cases.json")
    args = parser.parse_args()
    result = run_cases(Path(args.cases_file))
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["failed"] else 0)


if __name__ == "__main__":
    main()
