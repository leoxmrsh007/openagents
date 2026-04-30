"""Agent Coordinator - manages multi-agent orchestration."""

from __future__ import annotations

from typing import Dict, List, Optional, Any
from datetime import datetime

from .agent import Agent, AgentRole, DEFAULT_AGENTS
from .planner import TaskPlanner
from .router import TaskRouter


class AgentCoordinator:
    """
    Coordinates multiple specialized agents to handle complex tasks.

    The coordinator:
    1. Receives a task
    2. Plans the execution strategy
    3. Routes sub-tasks to appropriate agents
    4. Aggregates results
    5. Reviews and validates output

    Usage:
        coordinator = AgentCoordinator()
        result = await coordinator.handle("Create a Python web scraper with tests")
    """

    def __init__(self, agents: Optional[Dict[AgentRole, Agent]] = None):
        self.agents = agents or dict(DEFAULT_AGENTS)
        self.planner = TaskPlanner()
        self.router = TaskRouter(self.agents)
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.task_history: List[Dict[str, Any]] = []

    async def handle(self, task: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Handle a task through the full orchestration pipeline.

        Args:
            task: The task description.
            context: Optional additional context.

        Returns:
            Task result with metadata.
        """
        task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # 1. Plan
        plan = self.planner.create_plan(task, context)

        # 2. Route sub-tasks
        assignments = self.router.assign_tasks(plan)

        # 3. Execute (simulated - in production, each agent would be an LLM call)
        results = {}
        for sub_task, agent in assignments:
            results[sub_task["id"]] = {
                "agent": agent.name,
                "status": "completed",
                "output": f"[{agent.name}] Executed: {sub_task['description']}",
            }

        # 4. Aggregate
        aggregated = self._aggregate_results(plan, results)

        # 5. Record
        self.active_tasks[task_id] = {
            "task": task,
            "plan": plan,
            "results": results,
            "output": aggregated,
            "status": "completed",
            "timestamp": datetime.now().isoformat(),
        }
        self.task_history.append(self.active_tasks[task_id])

        return {
            "task_id": task_id,
            "output": aggregated,
            "sub_tasks": len(assignments),
            "agents_used": list(set(a.name for _, a in assignments)),
        }

    def add_agent(self, agent: Agent) -> None:
        """Add a new agent to the pool."""
        self.agents[agent.role] = agent
        self.router = TaskRouter(self.agents)

    def remove_agent(self, role: AgentRole) -> bool:
        """Remove an agent from the pool."""
        if role in self.agents and role != AgentRole.ORCHESTRATOR:
            del self.agents[role]
            self.router = TaskRouter(self.agents)
            return True
        return False

    def get_status(self) -> Dict[str, Any]:
        """Get coordinator status."""
        return {
            "agents": {role.value: agent.name for role, agent in self.agents.items()},
            "active_tasks": len(self.active_tasks),
            "total_tasks": len(self.task_history),
        }

    def _aggregate_results(self, plan: Dict, results: Dict) -> str:
        """Aggregate sub-task results into final output."""
        parts = []
        for step in plan.get("steps", []):
            step_id = step["id"]
            if step_id in results:
                parts.append(results[step_id]["output"])
        return "\n\n".join(parts) if parts else "No results generated."
