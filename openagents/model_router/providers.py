"""Model Provider abstraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ProviderType(str, Enum):
    OLLAMA = "ollama"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OPENROUTER = "openrouter"
    OPENAI_COMPATIBLE = "openai_compatible"


@dataclass
class ModelProvider:
    """
    Represents a model provider with connection details.
    """

    name: str
    provider_type: ProviderType
    base_url: str
    api_key: Optional[str] = None
    models: list[str] = field(default_factory=list)
    priority: int = 0
    enabled: bool = True

    def is_local(self) -> bool:
        return self.provider_type == ProviderType.OLLAMA

    def is_cloud(self) -> bool:
        return not self.is_local()
