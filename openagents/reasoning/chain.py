"""Reasoning Chain - step-by-step chain of thought."""

from __future__ import annotations

from typing import Dict, List, Any, Any
from datetime import datetime


class ReasoningChain:
    """
    Chain-of-thought reasoning implementation.

    Breaks a problem into sequential steps and reasons through each.
    """

    def __init__(self, problem: str):
        self.problem = problem
        self.steps: List[Dict[str, Any]] = []
        self.started_at = datetime.now().isoformat()

    def add_step(self, description: str, reasoning: str = "") -> "ReasoningChain":
        """Add a reasoning step."""
        self.steps.append(
            {
                "step": len(self.steps) + 1,
                "description": description,
                "reasoning": reasoning,
            }
        )
        return self

    def auto_generate_steps(self) -> "ReasoningChain":
        """Auto-generate reasoning steps based on problem type."""
        problem_lower = self.problem.lower()

        if any(w in problem_lower for w in ["代码", "code", "编程"]):
            self.add_step("理解需求", "分析问题要求和约束条件")
            self.add_step("设计方案", "设计实现方案和架构")
            self.add_step("编写代码", "实现具体代码逻辑")
            self.add_step("测试验证", "编写测试并验证正确性")
        elif any(w in problem_lower for w in ["分析", "analyze", "研究"]):
            self.add_step("定义问题", "明确研究问题和范围")
            self.add_step("收集信息", "搜集相关数据和资料")
            self.add_step("分析数据", "分析和综合收集的信息")
            self.add_step("得出结论", "基于分析得出结论")
        else:
            self.add_step("理解问题", "分析问题本质和要求")
            self.add_step("制定方案", "制定解决方案")
            self.add_step("执行方案", "实施解决方案")
            self.add_step("验证结果", "验证结果是否符合预期")

        return self

    def execute(self) -> Dict[str, Any]:
        """Execute the reasoning chain."""
        return {
            "problem": self.problem,
            "steps": self.steps,
            "total_steps": len(self.steps),
            "conclusion": f"通过{len(self.steps)}步推理完成: {self.problem}",
            "started_at": self.started_at,
        }
