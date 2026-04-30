"""Skill Executor - executes registered skills."""

from __future__ import annotations

from typing import Dict, Any, Optional
from .registry import SkillRegistry


class SkillExecutor:
    """
    Executes registered skills with their handlers.
    """

    def __init__(self, registry: SkillRegistry):
        self.registry = registry

    async def execute(self, skill_id: str, **kwargs) -> Any:
        """
        Execute a skill by ID.

        Args:
            skill_id: The skill to execute.
            **kwargs: Arguments to pass to the skill handler.

        Returns:
            Result from the skill handler.
        """
        skill = self.registry.get(skill_id)
        if not skill:
            return f"Skill not found: {skill_id}"

        if not skill.get("enabled", True):
            return f"Skill is disabled: {skill.get('name', skill_id)}"

        handler = self.registry.get_handler(skill_id)
        if handler:
            result = handler(**kwargs)
            self.registry.record_usage(skill_id)
            return result

        # No handler - return skill definition as info
        self.registry.record_usage(skill_id)
        return f"Skill '{skill.get('name', skill_id)}': {skill.get('action', 'No action defined')}"

    def execute_sync(self, skill_id: str, **kwargs) -> Any:
        """Synchronous version of execute."""
        import asyncio

        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Already in async context, run synchronously
                skill = self.registry.get(skill_id)
                if not skill or not skill.get("enabled", True):
                    return f"Skill not found or disabled: {skill_id}"
                handler = self.registry.get_handler(skill_id)
                if handler:
                    result = handler(**kwargs)
                    self.registry.record_usage(skill_id)
                    return result
                return f"Skill '{skill.get('name', skill_id)}': {skill.get('action', 'No action defined')}"
            return loop.run_until_complete(self.execute(skill_id, **kwargs))
        except RuntimeError:
            # No event loop, create one
            return asyncio.run(self.execute(skill_id, **kwargs))

