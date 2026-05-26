from backend.core.contracts import EvidenceBundle, VerificationResult


class AnswerVerifier:
    def verify(self, answer: str, evidence: EvidenceBundle) -> VerificationResult:
        checks: list[str] = []
        warnings: list[str] = []
        if evidence.route in {"structured", "mixed"} and evidence.result_count:
            if str(evidence.result_count) in answer.replace(",", "") or f"{evidence.result_count:,}" in answer:
                checks.append("result_count_present")
            else:
                warnings.append(f"response_missing_result_count:{evidence.result_count}")
        if "I don't know" in answer or "can't answer" in answer:
            checks.append("safe_refusal")
        return VerificationResult(passed=not warnings, checks=checks, warnings=warnings)
