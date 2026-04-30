"""Configuration management."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class OpenAgentsConfig:
    """Main configuration for OpenAgents."""

    # Persona
    persona_name: str = "OpenAgents"
    persona_template: str = "assistant"

    # Memory
    memory_dir: str = "data/memory"

    # Evolution
    evolution_enabled: bool = True
    evolution_interval_hours: int = 24

    # Model routing
    prefer_local: bool = True
    primary_model: str = "ollama/gemma4:26b"
    fallback_models: list = field(
        default_factory=lambda: [
            "ollama/qwen3.5:35b",
            "ollama/qwen3:14b-q4_K_M",
        ]
    )

    # Channels
    channels: Dict[str, Dict[str, Any]] = field(
        default_factory=lambda: {
            "cli": {"enabled": True},
            "feishu": {"enabled": False},
            "telegram": {"enabled": False},
            "web": {"enabled": False},
        }
    )

    # Data directory
    data_dir: str = "data"

    @classmethod
    def from_yaml(cls, path: str) -> "OpenAgentsConfig":
        """Load config from YAML file."""
        import yaml

        config_path = Path(path)
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            return cls(
                **{k: v for k, v in data.items() if k in cls.__dataclass_fields__}
            )
        return cls()

    @classmethod
    def from_env(cls) -> "OpenAgentsConfig":
        """Load config from environment variables."""
        return cls(
            persona_name=os.getenv("OA_PERSONA_NAME", "OpenAgents"),
            prefer_local=os.getenv("OA_PREFER_LOCAL", "true").lower() == "true",
            primary_model=os.getenv("OA_PRIMARY_MODEL", "ollama/gemma4:26b"),
            data_dir=os.getenv("OA_DATA_DIR", "data"),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "persona_name": self.persona_name,
            "persona_template": self.persona_template,
            "memory_dir": self.memory_dir,
            "evolution_enabled": self.evolution_enabled,
            "evolution_interval_hours": self.evolution_interval_hours,
            "prefer_local": self.prefer_local,
            "primary_model": self.primary_model,
            "fallback_models": self.fallback_models,
            "channels": self.channels,
            "data_dir": self.data_dir,
        }
