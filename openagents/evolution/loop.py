"""Evolution Loop - the self-improvement cycle."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime

from .pattern_extractor import PatternExtractor
from .skill_generator import SkillGenerator
from .feedback import FeedbackLearner


class EvolutionLoop:
    """
    Self-evolution loop that continuously improves the agent.

    Runs periodic reviews of interactions, extracts patterns, generates skills,
    and learns from feedback.

    Usage:
        loop = EvolutionLoop(memory_core, skill_registry)
        loop.record_interaction("user asked about Python", "provided code example", "positive")
        loop.run_cycle()  # Extracts patterns, generates skills, learns
    """

    def __init__(
        self,
        memory_core: Any = None,
        skill_registry: Any = None,
        data_dir: str = "data/evolution",
    ):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.memory_core = memory_core
        self.skill_registry = skill_registry

        self.pattern_extractor = PatternExtractor()
        self.skill_generator = SkillGenerator()
        self.feedback_learner = FeedbackLearner()

        self.interaction_log: List[Dict[str, Any]] = []
        self.evolution_history: List[Dict[str, Any]] = []
        self.cycle_count = 0

        self._load_state()

    def record_interaction(
        self,
        user_input: str,
        agent_response: str,
        outcome: str = "neutral",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Record an interaction for later evolution analysis.

        Args:
            user_input: What the user asked/said.
            agent_response: What the agent responded.
            outcome: 'positive', 'negative', or 'neutral'.
            metadata: Additional context.
        """
        entry = {
            "user_input": user_input,
            "agent_response": agent_response,
            "outcome": outcome,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
        }
        self.interaction_log.append(entry)
        self.feedback_learner.record(outcome, entry)

        # Persist
        self._save_state()

    def run_cycle(self) -> Dict[str, Any]:
        """
        Run one evolution cycle.

        Returns:
            Summary of what was learned/generated.
        """
        self.cycle_count += 1
        results = {
            "cycle": self.cycle_count,
            "timestamp": datetime.now().isoformat(),
            "patterns_found": 0,
            "skills_generated": 0,
            "lessons_learned": 0,
        }

        if not self.interaction_log:
            return results

        # 1. Extract patterns from interactions
        patterns = self.pattern_extractor.extract(self.interaction_log)
        results["patterns_found"] = len(patterns)

        # 2. Generate skills from successful patterns
        successful = [p for p in patterns if p.get("success_rate", 0) > 0.7]
        new_skills = self.skill_generator.generate(successful)
        results["skills_generated"] = len(new_skills)

        # 3. Learn from feedback
        lessons = self.feedback_learner.analyze()
        results["lessons_learned"] = len(lessons)

        # 4. Store to memory if available
        if self.memory_core:
            for pattern in patterns:
                self.memory_core.store_procedural(
                    trigger=pattern.get("trigger", ""),
                    action=pattern.get("action", ""),
                    success_rate=pattern.get("success_rate", 0.5),
                    tags=pattern.get("tags", []),
                )

        # 5. Register skills if available
        if self.skill_registry:
            for skill in new_skills:
                self.skill_registry.register(skill)

        # Record cycle
        self.evolution_history.append(results)

        # Clear processed interactions (keep recent ones)
        self.interaction_log = self.interaction_log[-100:]

        self._save_state()
        return results

    def get_evolution_summary(self) -> Dict[str, Any]:
        """Get summary of evolution progress."""
        return {
            "cycle_count": self.cycle_count,
            "total_interactions": len(self.interaction_log),
            "evolution_cycles": len(self.evolution_history),
            "recent_cycles": self.evolution_history[-5:],
            "feedback_stats": self.feedback_learner.get_stats(),
        }

    def _save_state(self) -> None:
        state = {
            "interaction_log": self.interaction_log[-500:],  # Keep last 500
            "evolution_history": self.evolution_history[-100:],
            "cycle_count": self.cycle_count,
        }
        state_file = self.data_dir / "state.json"
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def _load_state(self) -> None:
        state_file = self.data_dir / "state.json"
        if state_file.exists():
            with open(state_file, "r", encoding="utf-8") as f:
                state = json.load(f)
            self.interaction_log = state.get("interaction_log", [])
            self.evolution_history = state.get("evolution_history", [])
            self.cycle_count = state.get("cycle_count", 0)
