"""Fallback Strategy - automatic model fallback on failure."""

from __future__ import annotations

from typing import List


class FallbackStrategy:
    """
    Manages automatic fallback when a model fails.

    Tracks failures and prevents repeated attempts on broken models.
    """

    def __init__(self, max_consecutive_failures: int = 3):
        self.max_consecutive_failures = max_consecutive_failures
        self.failure_counts: dict[str, int] = {}
        self.circuit_breakers: dict[str, bool] = {}

    def record_failure(self, model_name: str) -> None:
        """Record a model failure."""
        self.failure_counts[model_name] = self.failure_counts.get(model_name, 0) + 1
        if self.failure_counts[model_name] >= self.max_consecutive_failures:
            self.circuit_breakers[model_name] = True
            print(f"[Fallback] Circuit breaker activated for {model_name}")

    def record_success(self, model_name: str) -> None:
        """Record a model success (resets failure count)."""
        self.failure_counts[model_name] = 0
        self.circuit_breakers.pop(model_name, None)

    def is_available(self, model_name: str) -> bool:
        """Check if a model is available (not circuit-broken)."""
        return not self.circuit_breakers.get(model_name, False)

    def get_chain(self, primary: str, all_models: List[str]) -> List[str]:
        """
        Get fallback chain starting from primary.

        Returns available models in order.
        """
        chain = []
        for model in all_models:
            if self.is_available(model):
                chain.append(model)
        return chain

    def get_stats(self) -> dict:
        return {
            "failure_counts": dict(self.failure_counts),
            "circuit_breakers": dict(self.circuit_breakers),
        }
