"""Feedback Learner - learns from user feedback signals."""

from __future__ import annotations

from typing import Dict, List, Any
from collections import Counter
from datetime import datetime


class FeedbackLearner:
    """
    Learns from explicit and implicit user feedback.

    Tracks outcomes and derives lessons for improving agent behavior.
    """

    def __init__(self):
        self.feedback_log: List[Dict[str, Any]] = []
        self.outcome_counts = Counter()
        self.pattern_outcomes: Dict[str, List[str]] = {}

    def record(self, outcome: str, interaction: Dict[str, Any]) -> None:
        """
        Record feedback for an interaction.

        Args:
            outcome: 'positive', 'negative', or 'neutral'.
            interaction: The interaction record.
        """
        self.feedback_log.append(
            {
                "outcome": outcome,
                "timestamp": datetime.now().isoformat(),
                "user_input_preview": interaction.get("user_input", "")[:100],
            }
        )
        self.outcome_counts[outcome] += 1

    def analyze(self) -> List[Dict[str, Any]]:
        """
        Analyze feedback and derive lessons.

        Returns:
            List of lessons learned.
        """
        lessons = []
        total = sum(self.outcome_counts.values())
        if total < 3:
            return lessons

        positive_rate = self.outcome_counts.get("positive", 0) / total
        negative_rate = self.outcome_counts.get("negative", 0) / total

        if positive_rate > 0.8:
            lessons.append(
                {
                    "type": "strength",
                    "message": "Overall performance is strong (>80% positive)",
                    "confidence": positive_rate,
                }
            )
        elif negative_rate > 0.3:
            lessons.append(
                {
                    "type": "improvement_needed",
                    "message": f"High negative rate ({negative_rate:.0%}). Review recent interactions.",
                    "confidence": negative_rate,
                }
            )

        # Analyze recent trends
        recent = self.feedback_log[-20:]
        recent_positive = sum(1 for f in recent if f["outcome"] == "positive")
        if len(recent) >= 10:
            recent_rate = recent_positive / len(recent)
            if recent_rate > 0.9:
                lessons.append(
                    {
                        "type": "trend",
                        "message": "Recent performance improving (>90% positive in last 20)",
                        "confidence": recent_rate,
                    }
                )

        return lessons

    def get_stats(self) -> Dict[str, Any]:
        """Get feedback statistics."""
        total = sum(self.outcome_counts.values())
        return {
            "total_feedback": total,
            "positive": self.outcome_counts.get("positive", 0),
            "negative": self.outcome_counts.get("negative", 0),
            "neutral": self.outcome_counts.get("neutral", 0),
            "positive_rate": self.outcome_counts.get("positive", 0) / max(total, 1),
        }
