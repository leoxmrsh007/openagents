"""Task Router - assigns sub-tasks to appropriate agents."""

from __future__ import annotations

from typing import Dict, List, Tuple, Any
from .agent import Agent, AgentRole


class TaskRouter:
    """
    Routes sub-tasks to the most appropriate agent based on capabilities.
    """

    # Task type to role mapping
    TYPE_ROLE_MAP = {
        "analysis": [AgentRole.RESEARCHER, AgentRole.CODER],
        "design": [AgentRole.PLANNER, AgentRole.CODER],
        "implementation": [AgentRole.CODER],
        "testing": [AgentRole.CODER, AgentRole.DEBUGGER],
        "review": [AgentRole.REVIEWER],
        "scoping": [AgentRole.RESEARCHER, AgentRole.PLANNER],
        "search": [AgentRole.RESEARCHER],
        "synthesis": [AgentRole.RESEARCHER, AgentRole.WRITER],
        "reproduction": [AgentRole.DEBUGGER],
        "diagnosis": [AgentRole.DEBUGGER],
        "fix": [AgentRole.CODER, AgentRole.DEBUGGER],
        "verification": [AgentRole.REVIEWER, AgentRole.DEBUGGER],
    }

    def __init__(self, agents: Dict[AgentRole, Agent]):
        self.agents = agents

    def assign_tasks(self, plan: Dict[str, Any]) -> List[Tuple[Dict[str, Any], Agent]]:
        """
        Assign plan steps to agents.

        Returns:
            List of (step, agent) tuples.
        """
        assignments = []
        for step in plan.get("steps", []):
            step_type = step.get("type", "")
            agent = self._find_best_agent(step_type)
            if agent:
                assignments.append((step, agent))
        return assignments

    def _find_best_agent(self, task_type: str) -> Agent | None:
        """Find the best agent for a task type."""
        preferred_roles = self.TYPE_ROLE_MAP.get(task_type, [AgentRole.ASSISTANT])

        for role in preferred_roles:
            if role in self.agents:
                return self.agents[role]

        # Fallback to orchestrator
        return self.agents.get(AgentRole.ORCHESTRATOR)
