"""Agent definition and roles."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any


class AgentRole(str, Enum):
    """Predefined agent roles in the orchestration system."""

    ORCHESTRATOR = "orchestrator"  # Main coordinator
    CODER = "coder"  # Code generation/review
    RESEARCHER = "researcher"  # Research/analysis
    WRITER = "writer"  # Content creation
    REVIEWER = "reviewer"  # Quality review
    PLANNER = "planner"  # Task planning
    DEBUGGER = "debugger"  # Debugging/troubleshooting
    ASSISTANT = "assistant"  # General assistant


@dataclass
class Agent:
    """
    Represents a specialized agent within the orchestration system.

    Each agent has a role, capabilities, and a persona configuration.
    """

    role: AgentRole
    name: str
    description: str
    capabilities: List[str] = field(default_factory=list)
    model_preference: Optional[str] = None
    max_concurrent_tasks: int = 1
    system_prompt_template: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def can_handle(self, task_type: str) -> bool:
        """Check if this agent can handle the given task type."""
        return task_type in self.capabilities or task_type == self.role.value

    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role.value,
            "name": self.name,
            "description": self.description,
            "capabilities": self.capabilities,
            "model_preference": self.model_preference,
            "max_concurrent_tasks": self.max_concurrent_tasks,
        }


# Predefined agent templates
DEFAULT_AGENTS = {
    AgentRole.ORCHESTRATOR: Agent(
        role=AgentRole.ORCHESTRATOR,
        name="Coordinator",
        description="Main coordinator that routes tasks and manages sub-agents",
        capabilities=["routing", "planning", "delegation", "review"],
        model_preference="anthropic/claude-sonnet-4",
    ),
    AgentRole.CODER: Agent(
        role=AgentRole.CODER,
        name="CodeMaster",
        description="Expert code generation and review agent",
        capabilities=["coding", "refactoring", "testing", "code_review"],
        model_preference="openai-codex/gpt-5.4",
    ),
    AgentRole.RESEARCHER: Agent(
        role=AgentRole.RESEARCHER,
        name="ResearchPro",
        description="Deep research and analysis agent",
        capabilities=["research", "analysis", "summarization", "fact_checking"],
        model_preference="anthropic/claude-sonnet-4",
    ),
    AgentRole.REVIEWER: Agent(
        role=AgentRole.REVIEWER,
        name="QualityGuard",
        description="Quality review and validation agent",
        capabilities=["review", "validation", "security_check", "performance_check"],
        model_preference="anthropic/claude-sonnet-4",
    ),
}
