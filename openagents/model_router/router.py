"""Model Router - routes requests to optimal model provider."""

from __future__ import annotations

from typing import Dict, List, Optional, Any
from .providers import ModelProvider, ProviderType
from .fallback import FallbackStrategy


class ModelRouter:
    """
    Routes model requests based on task type, cost, and availability.

    Strategy:
    1. Local-first for simple tasks (cost optimization)
    2. Cloud for complex reasoning (quality optimization)
    3. Automatic fallback on failure
    """

    def __init__(
        self,
        providers: List[ModelProvider],
        strategy: Optional[FallbackStrategy] = None,
    ):
        self.providers = {p.name: p for p in providers}
        self.fallback = strategy or FallbackStrategy()
        self.stats: Dict[str, int] = {"total_requests": 0, "fallbacks": 0}

    def select_model(
        self, task_type: str = "general", prefer_local: bool = True
    ) -> Optional[str]:
        """
        Select the best model for a task.

        Args:
            task_type: Type of task (coding, research, creative, general).
            prefer_local: Whether to prefer local models.

        Returns:
            Selected model name.
        """
        self.stats["total_requests"] += 1

        # Get enabled providers sorted by priority
        enabled = sorted(
            [p for p in self.providers.values() if p.enabled],
            key=lambda p: p.priority,
        )

        if prefer_local:
            # Try local first
            local = [p for p in enabled if p.is_local()]
            if local:
                return local[0].name

        # Fall back to cloud
        cloud = [p for p in enabled if p.is_cloud()]
        if cloud:
            return cloud[0].name

        # Any enabled
        return enabled[0].name if enabled else None

    def get_fallback_chain(self, primary: str) -> List[str]:
        """Get the fallback chain for a primary model."""
        return self.fallback.get_chain(primary, list(self.providers.keys()))

    def get_provider(self, name: str) -> Optional[ModelProvider]:
        """Get a provider by name."""
        return self.providers.get(name)

    def get_stats(self) -> Dict[str, Any]:
        return {
            **self.stats,
            "providers": {
                name: p.provider_type.value for name, p in self.providers.items()
            },
            "local_count": sum(1 for p in self.providers.values() if p.is_local()),
            "cloud_count": sum(1 for p in self.providers.values() if p.is_cloud()),
        }
