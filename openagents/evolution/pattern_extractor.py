"""Pattern Extractor - identifies recurring patterns from interactions."""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List, Any
from datetime import datetime


class PatternExtractor:
    """
    Extracts recurring patterns from interaction logs.

    Identifies:
    - Frequently asked question types
    - Successful response patterns
    - Common tool usage sequences
    - User preference patterns
    """

    def __init__(self):
        self.pattern_templates: Dict[str, List[str]] = {}

    def extract(self, interactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract patterns from a list of interactions.

        Args:
            interactions: List of interaction records.

        Returns:
            List of identified patterns with metadata.
        """
        patterns = []

        # 1. Extract question type patterns
        question_patterns = self._extract_question_patterns(interactions)
        patterns.extend(question_patterns)

        # 2. Extract response effectiveness patterns
        response_patterns = self._extract_response_patterns(interactions)
        patterns.extend(response_patterns)

        # 3. Extract user intent patterns
        intent_patterns = self._extract_intent_patterns(interactions)
        patterns.extend(intent_patterns)

        # 4. Extract tool usage patterns
        tool_patterns = self._extract_tool_patterns(interactions)
        patterns.extend(tool_patterns)

        # Deduplicate and score
        return self._deduplicate_and_score(patterns)

    def _extract_question_patterns(
        self, interactions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract patterns from user questions."""
        question_types = Counter()
        examples = {}

        for interaction in interactions:
            user_input = interaction.get("user_input", "").lower()

            if "如何" in user_input or "how" in user_input:
                qtype = "how_to"
            elif "什么" in user_input or "what" in user_input:
                qtype = "what_is"
            elif "为什么" in user_input or "why" in user_input:
                qtype = "why"
            elif "比较" in user_input or "compare" in user_input:
                qtype = "comparison"
            elif "帮我" in user_input or "help" in user_input:
                qtype = "help_request"
            elif "解释" in user_input or "explain" in user_input:
                qtype = "explanation"
            elif "创建" in user_input or "create" in user_input or "写" in user_input:
                qtype = "creation"
            else:
                qtype = "other"

            question_types[qtype] += 1
            if qtype not in examples:
                examples[qtype] = interaction.get("user_input", "")

        patterns = []
        for qtype, count in question_types.most_common():
            if count >= 2:  # At least 2 occurrences
                patterns.append(
                    {
                        "type": "question_pattern",
                        "trigger": f"User asks {qtype.replace('_', ' ')} questions",
                        "action": f"Provide {'step-by-step' if qtype == 'how_to' else 'concise' if qtype == 'what_is' else 'detailed'} response",
                        "frequency": count,
                        "success_rate": self._estimate_success(interactions, qtype),
                        "example": examples.get(qtype, ""),
                        "tags": ["question", qtype],
                    }
                )

        return patterns

    def _extract_response_patterns(
        self, interactions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract patterns from successful responses."""
        successful = [i for i in interactions if i.get("outcome") == "positive"]

        response_strategies = Counter()
        for interaction in successful:
            response = interaction.get("agent_response", "").lower()
            if len(response) < 100:
                strategy = "concise"
            elif "代码" in response or "code" in response or "```" in response:
                strategy = "code_example"
            elif "步骤" in response or "step" in response or "首先" in response:
                strategy = "step_by_step"
            elif "总结" in response or "summary" in response:
                strategy = "summary_first"
            else:
                strategy = "detailed"

            response_strategies[strategy] += 1

        patterns = []
        for strategy, count in response_strategies.most_common():
            if count >= 2:
                patterns.append(
                    {
                        "type": "response_pattern",
                        "trigger": f"When using {strategy} response strategy",
                        "action": f"Continue using {strategy} approach",
                        "frequency": count,
                        "success_rate": count / max(len(successful), 1),
                        "tags": ["response", strategy],
                    }
                )

        return patterns

    def _extract_intent_patterns(
        self, interactions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract user intent patterns."""
        intents = Counter()
        for interaction in interactions:
            user_input = interaction.get("user_input", "").lower()

            if any(w in user_input for w in ["代码", "code", "编程", "program"]):
                intents["coding"] += 1
            elif any(w in user_input for w in ["研究", "research", "分析", "analyze"]):
                intents["research"] += 1
            elif any(w in user_input for w in ["写", "write", "文章", "article"]):
                intents["writing"] += 1
            elif any(w in user_input for w in ["配置", "config", "设置", "setup"]):
                intents["configuration"] += 1
            elif any(w in user_input for w in ["调试", "debug", "修复", "fix"]):
                intents["debugging"] += 1

        patterns = []
        for intent, count in intents.most_common():
            if count >= 2:
                patterns.append(
                    {
                        "type": "intent_pattern",
                        "trigger": f"User intent: {intent}",
                        "action": f"Adapt to {intent} mode",
                        "frequency": count,
                        "success_rate": self._estimate_success(interactions, intent),
                        "tags": ["intent", intent],
                    }
                )

        return patterns

    def _extract_tool_patterns(
        self, interactions: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract tool usage patterns."""
        tool_usage = Counter()
        for interaction in interactions:
            metadata = interaction.get("metadata", {})
            tools_used = metadata.get("tools_used", [])
            if isinstance(tools_used, list):
                for tool in tools_used:
                    tool_usage[tool] += 1

        patterns = []
        for tool, count in tool_usage.most_common():
            if count >= 3:
                patterns.append(
                    {
                        "type": "tool_pattern",
                        "trigger": f"When task involves {tool}",
                        "action": f"Use {tool} tool",
                        "frequency": count,
                        "success_rate": 0.8,  # Assumed
                        "tags": ["tool", tool],
                    }
                )

        return patterns

    def _estimate_success(
        self, interactions: List[Dict[str, Any]], category: str
    ) -> float:
        """Estimate success rate for a category."""
        relevant = [
            i
            for i in interactions
            if category in i.get("user_input", "").lower()
            or category in str(i.get("metadata", {})).lower()
        ]
        if not relevant:
            return 0.5
        successes = sum(1 for i in relevant if i.get("outcome") == "positive")
        return successes / len(relevant)

    def _deduplicate_and_score(
        self, patterns: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Remove duplicates and score patterns."""
        seen = set()
        unique = []
        for pattern in patterns:
            key = pattern["trigger"] + pattern["action"]
            if key not in seen:
                seen.add(key)
                # Score = frequency * success_rate
                pattern["score"] = pattern["frequency"] * pattern["success_rate"]
                unique.append(pattern)

        unique.sort(key=lambda x: -x["score"])
        return unique
