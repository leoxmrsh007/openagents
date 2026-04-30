"""Adaptive persona - evolves based on user interaction patterns."""

from __future__ import annotations

from typing import Dict, List, Optional, Any
from datetime import datetime
from .persona import Persona
from .traits import TraitSystem


class AdaptivePersona:
    """
    Persona that adapts to user preferences and interaction patterns.

    Tracks user signals and gradually adjusts persona traits to better
    serve the individual user.

    Usage:
        adapter = AdaptivePersona(base_persona)
        adapter.observe("user prefers concise responses")
        adapter.observe("user likes technical details", signal_type="preference")
        adapter.adapt()
        adapted_persona = adapter.get_adapted_persona()
    """

    def __init__(self, base_persona: Persona):
        self.base_persona = base_persona
        self.observations: List[Dict[str, Any]] = []
        self.user_preferences: Dict[str, float] = {}
        self.interaction_patterns: Dict[str, int] = {}
        self.adaptation_count = 0

    def observe(
        self, signal: str, signal_type: str = "implicit", weight: float = 1.0
    ) -> None:
        """
        Record a user signal for adaptation.

        Args:
            signal: Description of the observed signal.
            signal_type: 'explicit' (user stated) or 'implicit' (inferred).
            weight: Importance weight (0.0-1.0).
        """
        self.observations.append(
            {
                "signal": signal,
                "type": signal_type,
                "weight": weight,
                "timestamp": datetime.now().isoformat(),
            }
        )

    def record_preference(self, trait: str, value: float) -> None:
        """Record a direct user preference for a trait."""
        if trait in self.user_preferences:
            # Exponential moving average
            old = self.user_preferences[trait]
            self.user_preferences[trait] = old * 0.7 + value * 0.3
        else:
            self.user_preferences[trait] = value

    def record_pattern(self, pattern: str) -> None:
        """Record an interaction pattern (e.g., 'asks_follow_up', 'provides_detail')."""
        self.interaction_patterns[pattern] = (
            self.interaction_patterns.get(pattern, 0) + 1
        )

    def adapt(self) -> Persona:
        """
        Adapt persona based on accumulated observations and preferences.

        Returns:
            New adapted persona.
        """
        # Create a copy of the base persona
        adapted = Persona(
            config=self.base_persona.config,
            traits=dict(self.base_persona.traits),
            behavioral_rules=list(self.base_persona.behavioral_rules),
        )

        # Apply user preferences
        for trait, value in self.user_preferences.items():
            adapted.set_trait(trait, value)

        # Infer traits from observations
        for obs in self.observations[-50:]:  # Last 50 observations
            signal = obs["signal"].lower()
            weight = obs["weight"] * (1.0 if obs["type"] == "explicit" else 0.5)

            # Map signals to trait adjustments
            if any(w in signal for w in ["concise", "brief", "short"]):
                adapted.set_trait(
                    "verbosity", adapted.get_trait("verbosity") - 0.1 * weight
                )
            if any(w in signal for w in ["detailed", "explain", "more"]):
                adapted.set_trait(
                    "verbosity", adapted.get_trait("verbosity") + 0.1 * weight
                )
            if any(w in signal for w in ["technical", "code", "implementation"]):
                adapted.set_trait(
                    "precision", adapted.get_trait("precision", 0.5) + 0.1 * weight
                )
            if any(w in signal for w in ["creative", "imagine", "story"]):
                adapted.set_trait(
                    "creativity", adapted.get_trait("creativity", 0.5) + 0.1 * weight
                )
            if any(w in signal for w in ["formal", "professional"]):
                adapted.set_trait(
                    "formality", adapted.get_trait("formality", 0.5) + 0.1 * weight
                )
            if any(w in signal for w in ["casual", "friendly", "relaxed"]):
                adapted.set_trait(
                    "formality", adapted.get_trait("formality", 0.5) - 0.1 * weight
                )

        self.adaptation_count += 1
        return adapted

    def get_adapted_persona(self) -> Persona:
        """Get the current adapted persona (adapts if needed)."""
        if self.observations or self.user_preferences:
            return self.adapt()
        return self.base_persona

    def get_adaptation_summary(self) -> Dict[str, Any]:
        """Get summary of adaptation state."""
        return {
            "observations_count": len(self.observations),
            "preferences_count": len(self.user_preferences),
            "patterns_count": len(self.interaction_patterns),
            "adaptation_count": self.adaptation_count,
            "top_preferences": dict(
                sorted(self.user_preferences.items(), key=lambda x: -x[1])[:10]
            ),
            "top_patterns": dict(
                sorted(self.interaction_patterns.items(), key=lambda x: -x[1])[:10]
            ),
        }

    def reset(self) -> None:
        """Reset all adaptation state."""
        self.observations.clear()
        self.user_preferences.clear()
        self.interaction_patterns.clear()
        self.adaptation_count = 0
