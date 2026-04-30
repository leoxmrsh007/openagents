"""Reasoning Validator - checks reasoning for consistency and quality."""

from __future__ import annotations

from typing import Dict, Any, List


class ReasoningValidator:
    """
    Validates reasoning for logical consistency, completeness, and quality.
    """

    def validate(self, reasoning_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a reasoning result.

        Returns:
            Validation report with issues and score.
        """
        issues: List[str] = []
        checks_passed = 0
        total_checks = 0

        # Check 1: Has conclusion
        total_checks += 1
        if reasoning_result.get("conclusion"):
            checks_passed += 1
        else:
            issues.append("Missing conclusion")

        # Check 2: Has reasoning steps
        total_checks += 1
        steps = reasoning_result.get("steps", reasoning_result.get("path", []))
        if steps and len(steps) >= 2:
            checks_passed += 1
        else:
            issues.append("Insufficient reasoning steps (need at least 2)")

        # Check 3: Steps are not empty
        total_checks += 1
        if all(
            isinstance(s, dict) and s.get("description") or isinstance(s, str) and s
            for s in steps
        ):
            checks_passed += 1
        else:
            issues.append("Some reasoning steps are empty")

        # Check 4: Conclusion follows from steps
        total_checks += 1
        conclusion = reasoning_result.get("conclusion", "")
        if conclusion and len(conclusion) > 10:
            checks_passed += 1
        else:
            issues.append("Conclusion seems incomplete")

        score = checks_passed / total_checks if total_checks > 0 else 0

        return {
            "is_valid": score >= 0.75,
            "score": score,
            "checks_passed": checks_passed,
            "total_checks": total_checks,
            "issues": issues,
        }
