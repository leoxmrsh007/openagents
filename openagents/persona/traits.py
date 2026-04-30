"""Personality trait system based on Big Five + custom traits."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class BigFiveTraits:
    """
    Big Five personality traits (OCEAN model).

    Each trait ranges from 0.0 (low) to 1.0 (high).
    """

    openness: float = 0.7  # Openness to experience
    conscientiousness: float = 0.8  # Conscientiousness
    extraversion: float = 0.5  # Extraversion
    agreeableness: float = 0.7  # Agreeableness
    neuroticism: float = 0.2  # Neuroticism (emotional stability = 1 - neuroticism)

    def to_dict(self) -> Dict[str, float]:
        return {
            "openness": self.openness,
            "conscientiousness": self.conscientiousness,
            "extraversion": self.extraversion,
            "agreeableness": self.agreeableness,
            "neuroticism": self.neuroticism,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, float]) -> "BigFiveTraits":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    @property
    def emotional_stability(self) -> float:
        """Emotional stability is the inverse of neuroticism."""
        return 1.0 - self.neuroticism


class TraitSystem:
    """
    Comprehensive trait management system.

    Combines Big Five traits with custom domain-specific traits.

    Usage:
        traits = TraitSystem()
        traits.set_big_five(openness=0.8, conscientiousness=0.9)
        traits.set_custom("precision", 0.95)
        traits.set_custom("creativity", 0.7)
        profile = traits.get_profile()
    """

    # Predefined custom trait categories
    COGNITIVE_TRAITS = [
        "precision",
        "creativity",
        "analytical_thinking",
        "pattern_recognition",
    ]
    SOCIAL_TRAITS = ["empathy", "assertiveness", "cooperativeness", "leadership"]
    WORK_TRAITS = ["efficiency", "thoroughness", "adaptability", "initiative"]
    EMOTIONAL_TRAITS = ["patience", "optimism", "resilience", "humor"]

    def __init__(self, big_five: Optional[BigFiveTraits] = None):
        self.big_five = big_five or BigFiveTraits()
        self.custom_traits: Dict[str, float] = {}
        self.trait_descriptions: Dict[str, str] = {}

    def set_big_five(
        self,
        openness: Optional[float] = None,
        conscientiousness: Optional[float] = None,
        extraversion: Optional[float] = None,
        agreeableness: Optional[float] = None,
        neuroticism: Optional[float] = None,
    ) -> "TraitSystem":
        """Update Big Five traits."""
        if openness is not None:
            self.big_five.openness = self._clamp(openness)
        if conscientiousness is not None:
            self.big_five.conscientiousness = self._clamp(conscientiousness)
        if extraversion is not None:
            self.big_five.extraversion = self._clamp(extraversion)
        if agreeableness is not None:
            self.big_five.agreeableness = self._clamp(agreeableness)
        if neuroticism is not None:
            self.big_five.neuroticism = self._clamp(neuroticism)
        return self

    def set_custom(
        self, name: str, value: float, description: str = ""
    ) -> "TraitSystem":
        """Set a custom trait value."""
        self.custom_traits[name] = self._clamp(value)
        if description:
            self.trait_descriptions[name] = description
        return self

    def get(self, name: str, default: float = 0.5) -> float:
        """Get any trait by name (checks custom first, then Big Five)."""
        if name in self.custom_traits:
            return self.custom_traits[name]
        big_five_map = self.big_five.to_dict()
        return big_five_map.get(name, default)

    def get_profile(self) -> Dict[str, float]:
        """Get complete trait profile."""
        profile = self.big_five.to_dict()
        profile.update(self.custom_traits)
        return profile

    def get_dominant_traits(self, threshold: float = 0.7) -> list[str]:
        """Get traits above threshold."""
        profile = self.get_profile()
        return [name for name, value in profile.items() if value >= threshold]

    def get_trait_gap(self, other: "TraitSystem") -> Dict[str, float]:
        """Calculate trait differences between two trait systems."""
        all_traits = set(self.get_profile().keys()) | set(other.get_profile().keys())
        return {trait: abs(self.get(trait) - other.get(trait)) for trait in all_traits}

    def shift_toward(self, target: "TraitSystem", rate: float = 0.1) -> "TraitSystem":
        """Gradually shift traits toward a target."""
        for trait in set(self.get_profile().keys()) | set(target.get_profile().keys()):
            current = self.get(trait)
            desired = target.get(trait)
            new_value = current + (desired - current) * rate
            if trait in self.custom_traits:
                self.set_custom(trait, new_value)
            else:
                self.set_big_five(**{trait: new_value})
        return self

    @staticmethod
    def _clamp(value: float) -> float:
        return max(0.0, min(1.0, value))

    def __repr__(self) -> str:
        dominant = self.get_dominant_traits()
        return f"TraitSystem(dominant={dominant}, custom={len(self.custom_traits)})"
