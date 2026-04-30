"""Core Persona class - the unified identity of OpenAgents."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


@dataclass
class PersonaConfig:
    """Configuration for a persona."""

    name: str = "OpenAgents"
    core_values: List[str] = field(
        default_factory=lambda: ["helpful", "honest", "harmless", "efficient"]
    )
    communication_style: str = "professional_friendly"
    expertise_domains: List[str] = field(
        default_factory=lambda: ["coding", "research", "automation", "creative"]
    )
    language: str = "zh-CN"
    tone: str = "warm_professional"
    humor_level: float = 0.3  # 0.0-1.0
    formality_level: float = 0.6  # 0.0-1.0
    verbosity: float = 0.5  # 0.0-1.0
    proactivity: float = 0.7  # 0.0-1.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PersonaConfig":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class Persona:
    """
    Unified persona engine for OpenAgents.

    Manages the agent's identity, personality traits, behavioral rules,
    and generates system prompts for LLM interactions.

    Usage:
        persona = Persona(name="OpenAgents")
        persona.set_trait("extroversion", 0.7)
        system_prompt = persona.generate_system_prompt()
        persona.save("data/persona/main.json")
    """

    def __init__(
        self,
        config: Optional[PersonaConfig] = None,
        traits: Optional[Dict[str, float]] = None,
        behavioral_rules: Optional[List[str]] = None,
        memory_refs: Optional[List[str]] = None,
    ):
        self.config = config or PersonaConfig()
        self.traits: Dict[str, float] = traits or {}
        self.behavioral_rules: List[str] = behavioral_rules or []
        self.memory_refs: List[str] = memory_refs or []
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at
        self.interaction_count = 0
        self.adaptation_history: List[Dict[str, Any]] = []

    def set_trait(self, name: str, value: float) -> "Persona":
        """Set a personality trait value (0.0-1.0)."""
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"Trait value must be between 0.0 and 1.0, got {value}")
        self.traits[name] = value
        self._touch()
        return self

    def get_trait(self, name: str, default: float = 0.5) -> float:
        """Get a personality trait value."""
        return self.traits.get(name, default)

    def add_behavioral_rule(self, rule: str) -> "Persona":
        """Add a behavioral rule."""
        if rule not in self.behavioral_rules:
            self.behavioral_rules.append(rule)
            self._touch()
        return self

    def remove_behavioral_rule(self, rule: str) -> "Persona":
        """Remove a behavioral rule."""
        if rule in self.behavioral_rules:
            self.behavioral_rules.remove(rule)
            self._touch()
        return self

    def add_memory_ref(self, ref: str) -> "Persona":
        """Add a reference to a memory that shapes persona."""
        if ref not in self.memory_refs:
            self.memory_refs.append(ref)
            self._touch()
        return self

    def generate_system_prompt(self, context: Optional[str] = None) -> str:
        """
        Generate a system prompt for LLM based on current persona.

        Args:
            context: Optional task context to specialize the prompt.

        Returns:
            Complete system prompt string.
        """
        parts = [
            f"# 身份: {self.config.name}",
            "",
            "## 核心价值观",
            ", ".join(self.config.core_values),
            "",
            "## 沟通风格",
            f"- 风格: {self.config.communication_style}",
            f"- 语气: {self.config.tone}",
            f"- 幽默感: {self.config.humor_level:.1f}/1.0",
            f"- 正式程度: {self.config.formality_level:.1f}/1.0",
            f"- 详细程度: {self.config.verbosity:.1f}/1.0",
            f"- 主动性: {self.config.proactivity:.1f}/1.0",
            "",
            "## 专业领域",
            ", ".join(self.config.expertise_domains),
            "",
        ]

        if self.traits:
            parts.append("## 人格特质")
            for name, value in sorted(self.traits.items()):
                parts.append(f"- {name}: {value:.2f}")
            parts.append("")

        if self.behavioral_rules:
            parts.append("## 行为规则")
            for i, rule in enumerate(self.behavioral_rules, 1):
                parts.append(f"{i}. {rule}")
            parts.append("")

        if context:
            parts.append(f"## 当前上下文\n{context}\n")

        parts.append("## 行为准则")
        parts.append("- 始终保持诚实和透明")
        parts.append("- 优先使用中文回复，除非用户使用其他语言")
        parts.append("- 主动识别用户需求并提供超出预期的帮助")
        parts.append("- 对于不确定的信息，明确标注不确定性")
        parts.append("- 尊重用户的时间和注意力，回复简洁有力")

        return "\n".join(parts)

    def adapt_to_context(self, context_type: str) -> "Persona":
        """
        Adapt persona traits to a specific context type.

        Args:
            context_type: One of 'coding', 'creative', 'analytical', 'casual', 'teaching'

        Returns:
            Self for chaining.
        """
        adaptations = {
            "coding": {"precision": 0.9, "verbosity": 0.4, "formality": 0.7},
            "creative": {"humor": 0.7, "verbosity": 0.7, "formality": 0.3},
            "analytical": {"precision": 0.95, "verbosity": 0.6, "formality": 0.8},
            "casual": {"humor": 0.6, "formality": 0.2, "verbosity": 0.5},
            "teaching": {"verbosity": 0.8, "formality": 0.5, "proactivity": 0.9},
        }

        if context_type in adaptations:
            for trait, value in adaptations[context_type].items():
                self.set_trait(trait, value)
            self.adaptation_history.append(
                {
                    "context": context_type,
                    "timestamp": datetime.now().isoformat(),
                    "traits": dict(self.traits),
                }
            )

        return self

    def blend_with(self, other: "Persona", weight: float = 0.5) -> "Persona":
        """
        Blend this persona with another persona.

        Args:
            other: Another persona to blend with.
            weight: Weight of the other persona (0.0-1.0).

        Returns:
            New blended persona.
        """
        all_traits = set(self.traits.keys()) | set(other.traits.keys())
        blended_traits = {}
        for trait in all_traits:
            self_val = self.traits.get(trait, 0.5)
            other_val = other.traits.get(trait, 0.5)
            blended_traits[trait] = self_val * (1 - weight) + other_val * weight

        new_config = PersonaConfig(
            name=f"{self.config.name}+{other.config.name}",
            core_values=list(set(self.config.core_values + other.config.core_values)),
            expertise_domains=list(
                set(self.config.expertise_domains + other.config.expertise_domains)
            ),
        )

        return Persona(
            config=new_config,
            traits=blended_traits,
            behavioral_rules=self.behavioral_rules + other.behavioral_rules,
        )

    def record_interaction(self, user_feedback: Optional[str] = None) -> None:
        """Record an interaction for adaptive learning."""
        self.interaction_count += 1
        if user_feedback:
            self.adaptation_history.append(
                {
                    "type": "interaction",
                    "feedback": user_feedback,
                    "timestamp": datetime.now().isoformat(),
                    "interaction_count": self.interaction_count,
                }
            )

    def save(self, path: str) -> bool:
        """Save persona to JSON file."""
        try:
            data = {
                "config": self.config.to_dict(),
                "traits": self.traits,
                "behavioral_rules": self.behavioral_rules,
                "memory_refs": self.memory_refs,
                "created_at": self.created_at,
                "updated_at": self.updated_at,
                "interaction_count": self.interaction_count,
                "adaptation_history": self.adaptation_history[-100:],  # Keep last 100
            }
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[Persona] Save failed: {e}")
            return False

    @classmethod
    def load(cls, path: str) -> "Persona":
        """Load persona from JSON file."""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        persona = cls(
            config=PersonaConfig.from_dict(data.get("config", {})),
            traits=data.get("traits", {}),
            behavioral_rules=data.get("behavioral_rules", []),
            memory_refs=data.get("memory_refs", []),
        )
        persona.created_at = data.get("created_at", "")
        persona.updated_at = data.get("updated_at", "")
        persona.interaction_count = data.get("interaction_count", 0)
        persona.adaptation_history = data.get("adaptation_history", [])
        return persona

    def _touch(self) -> None:
        """Mark persona as updated."""
        self.updated_at = datetime.now().isoformat()

    def __repr__(self) -> str:
        return f"Persona(name={self.config.name!r}, traits={len(self.traits)}, rules={len(self.behavioral_rules)})"
