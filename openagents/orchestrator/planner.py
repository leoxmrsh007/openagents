"""Task Planner - breaks down tasks into sub-tasks."""

from __future__ import annotations

import hashlib
from typing import Dict, List, Optional, Any


class TaskPlanner:
    """
    Breaks complex tasks into ordered sub-tasks with dependencies.

    Uses rule-based decomposition patterns.
    """

    # Decomposition patterns
    PATTERNS = {
        "coding": [
            {"type": "analysis", "description": "分析需求和现有代码结构"},
            {"type": "design", "description": "设计实现方案"},
            {"type": "implementation", "description": "编写代码实现"},
            {"type": "testing", "description": "编写并运行测试"},
            {"type": "review", "description": "代码审查和优化"},
        ],
        "research": [
            {"type": "scoping", "description": "确定研究范围和问题"},
            {"type": "search", "description": "搜集相关信息"},
            {"type": "analysis", "description": "分析和综合信息"},
            {"type": "synthesis", "description": "撰写研究报告"},
        ],
        "debugging": [
            {"type": "reproduction", "description": "复现问题"},
            {"type": "diagnosis", "description": "诊断根因"},
            {"type": "fix", "description": "实施修复"},
            {"type": "verification", "description": "验证修复"},
        ],
    }

    def create_plan(self, task: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a task plan by decomposing the task.

        Args:
            task: Task description.
            context: Optional context.

        Returns:
            Plan with steps, dependencies, and metadata.
        """
        task_type = self._classify_task(task)
        steps = self.PATTERNS.get(task_type, self.PATTERNS["coding"])

        plan_steps = []
        for i, step_template in enumerate(steps):
            step_id = hashlib.md5(f"{task}_{i}".encode()).hexdigest()[:8]
            plan_steps.append(
                {
                    "id": step_id,
                    "type": step_template["type"],
                    "description": step_template["description"],
                    "task": task,
                    "depends_on": [plan_steps[i - 1]["id"]] if i > 0 else [],
                    "status": "pending",
                }
            )

        return {
            "task": task,
            "context": context or "",
            "type": task_type,
            "steps": plan_steps,
            "total_steps": len(plan_steps),
        }

    def _classify_task(self, task: str) -> str:
        """Classify task type based on keywords."""
        task_lower = task.lower()
        if any(w in task_lower for w in ["debug", "修复", "bug", "error", "错误"]):
            return "debugging"
        elif any(
            w in task_lower for w in ["研究", "research", "分析", "analyze", "调查"]
        ):
            return "research"
        elif any(
            w in task_lower for w in ["代码", "code", "编程", "program", "写", "创建"]
        ):
            return "coding"
        return "coding"  # Default
