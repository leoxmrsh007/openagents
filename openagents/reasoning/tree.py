"""Reasoning Tree - tree of thoughts exploration."""

from __future__ import annotations

from typing import Dict, List, Any, Optional
from datetime import datetime


class ReasoningTree:
    """
    Tree-of-thoughts reasoning implementation.

    Explores multiple reasoning paths in parallel and selects the best.
    """

    def __init__(self, problem: str, max_depth: int = 3, max_branches: int = 3):
        self.problem = problem
        self.max_depth = max_depth
        self.max_branches = max_branches
        self.root: Dict[str, Any] = {
            "thought": f"分析问题: {problem}",
            "depth": 0,
            "children": [],
            "score": 0.0,
        }
        self.started_at = datetime.now().isoformat()

    def _generate_branches(self, node: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate possible next thoughts from current node."""
        depth = node["depth"]
        branches = []

        if depth == 0:
            branches = [
                {
                    "thought": "方法一: 直接解决方案",
                    "depth": 1,
                    "children": [],
                    "score": 0.0,
                },
                {
                    "thought": "方法二: 分步分析方案",
                    "depth": 1,
                    "children": [],
                    "score": 0.0,
                },
                {
                    "thought": "方法三: 探索性方案",
                    "depth": 1,
                    "children": [],
                    "score": 0.0,
                },
            ]
        elif depth == 1:
            parent_thought = node["thought"]
            if "直接" in parent_thought:
                branches = [
                    {
                        "thought": "实施直接方案",
                        "depth": 2,
                        "children": [],
                        "score": 0.0,
                    },
                    {
                        "thought": "评估直接方案风险",
                        "depth": 2,
                        "children": [],
                        "score": 0.0,
                    },
                ]
            elif "分步" in parent_thought:
                branches = [
                    {"thought": "第一步分析", "depth": 2, "children": [], "score": 0.0},
                    {"thought": "第二步分析", "depth": 2, "children": [], "score": 0.0},
                ]
            else:
                branches = [
                    {"thought": "探索方案A", "depth": 2, "children": [], "score": 0.0},
                    {"thought": "探索方案B", "depth": 2, "children": [], "score": 0.0},
                ]
        elif depth == 2:
            branches = [
                {"thought": "得出结论", "depth": 3, "children": [], "score": 0.0},
            ]

        return branches[: self.max_branches]

    def _build_tree(self, node: Dict[str, Any]) -> None:
        """Recursively build the reasoning tree."""
        if node["depth"] >= self.max_depth:
            return

        branches = self._generate_branches(node)
        node["children"] = branches

        for child in branches:
            self._build_tree(child)

    def _score_path(self, node: Dict[str, Any]) -> float:
        """Score a reasoning path."""
        if not node["children"]:
            # Leaf node - higher score for conclusion
            return (
                1.0
                if "结论" in node["thought"] or "conclusion" in node["thought"].lower()
                else 0.5
            )

        max_child_score = max(self._score_path(child) for child in node["children"])
        return max_child_score * 0.9  # Slight decay per level

    def _find_best_path(self, node: Dict[str, Any]) -> Dict[str, Any]:
        """Find the best reasoning path through the tree."""
        if not node["children"]:
            return {"path": [node["thought"]], "score": self._score_path(node)}

        best_child = max(node["children"], key=self._score_path)
        child_result = self._find_best_path(best_child)

        return {
            "path": [node["thought"]] + child_result["path"],
            "score": child_result["score"],
        }

    def find_best_path(self) -> Dict[str, Any]:
        """Build tree and find best reasoning path."""
        self._build_tree(self.root)
        result = self._find_best_path(self.root)

        return {
            "problem": self.problem,
            "path": result["path"],
            "score": result["score"],
            "total_nodes": self._count_nodes(self.root),
            "started_at": self.started_at,
            "conclusion": result["path"][-1] if result["path"] else "",
        }

    def _count_nodes(self, node: Dict[str, Any]) -> int:
        """Count total nodes in tree."""
        count = 1
        for child in node.get("children", []):
            count += self._count_nodes(child)
        return count
