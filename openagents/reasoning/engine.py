"""Reasoning Engine - deep logical reasoning."""

from __future__ import annotations

from typing import Dict, List, Optional, Any
from .chain import ReasoningChain
from .tree import ReasoningTree
from .validator import ReasoningValidator


class ReasoningEngine:
    """
    Deep reasoning engine that combines chain-of-thought and tree-of-thoughts.

    Supports:
    - Chain reasoning: sequential step-by-step reasoning
    - Tree reasoning: branching exploration of multiple paths
    - Validation: checking reasoning for consistency
    """

    def __init__(self):
        self.validator = ReasoningValidator()
        self.history: List[Dict[str, Any]] = []

    def reason_chain(
        self, problem: str, steps: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Perform chain-of-thought reasoning.

        Args:
            problem: The problem to reason about.
            steps: Optional predefined reasoning steps.

        Returns:
            Reasoning result with conclusion.
        """
        chain = ReasoningChain(problem)
        if steps:
            for step in steps:
                chain.add_step(step)
        else:
            chain.auto_generate_steps()

        result = chain.execute()
        validation = self.validator.validate(result)

        self.history.append(
            {
                "type": "chain",
                "problem": problem,
                "result": result,
                "valid": validation["is_valid"],
            }
        )

        return {
            "type": "chain",
            "conclusion": result.get("conclusion", ""),
            "steps": result.get("steps", []),
            "validation": validation,
        }

    def reason_tree(
        self, problem: str, max_depth: int = 3, max_branches: int = 3
    ) -> Dict[str, Any]:
        """
        Perform tree-of-thoughts reasoning.

        Args:
            problem: The problem to reason about.
            max_depth: Maximum depth of reasoning tree.
            max_branches: Maximum branches per node.

        Returns:
            Best reasoning path with conclusion.
        """
        tree = ReasoningTree(problem, max_depth=max_depth, max_branches=max_branches)
        best_path = tree.find_best_path()
        validation = self.validator.validate(best_path)

        self.history.append(
            {
                "type": "tree",
                "problem": problem,
                "result": best_path,
                "valid": validation["is_valid"],
            }
        )

        return {
            "type": "tree",
            "conclusion": best_path.get("conclusion", ""),
            "path": best_path.get("path", []),
            "validation": validation,
        }

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_reasoning": len(self.history),
            "chain_reasoning": sum(1 for h in self.history if h["type"] == "chain"),
            "tree_reasoning": sum(1 for h in self.history if h["type"] == "tree"),
            "valid_rate": sum(1 for h in self.history if h.get("valid"))
            / max(len(self.history), 1),
        }
