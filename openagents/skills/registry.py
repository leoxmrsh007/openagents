"""Skill Registry - central registration for all skills."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime


class SkillRegistry:
    """
    Central registry for all skills across the system.

    Supports:
    - Registration of built-in, user, and auto-generated skills
    - Search by name, tag, or trigger
    - Enable/disable skills
    - Usage tracking
    """

    def __init__(self, storage_dir: str = "data/skills/registry"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.skills: Dict[str, Dict[str, Any]] = {}
        self.handlers: Dict[str, Callable] = {}
        self._load()

    def register(
        self,
        skill_def: Dict[str, Any],
        handler: Optional[Callable] = None,
    ) -> str:
        """
        Register a skill.

        Args:
            skill_def: Skill definition dict.
            handler: Optional callable to execute the skill.

        Returns:
            Skill ID.
        """
        skill_id = skill_def.get("id", f"skill_{len(self.skills)}")
        skill_def["id"] = skill_id
        skill_def["registered_at"] = datetime.now().isoformat()
        skill_def["enabled"] = skill_def.get("enabled", True)
        skill_def["usage_count"] = skill_def.get("usage_count", 0)

        self.skills[skill_id] = skill_def
        if handler:
            self.handlers[skill_id] = handler

        self._save()
        return skill_id

    def get(self, skill_id: str) -> Optional[Dict[str, Any]]:
        """Get skill definition by ID."""
        return self.skills.get(skill_id)

    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search skills by name, description, tags, or trigger."""
        query_lower = query.lower()
        scored = []

        for skill_id, skill in self.skills.items():
            if not skill.get("enabled", True):
                continue

            score = 0
            if query_lower in skill.get("name", "").lower():
                score += 20
            if query_lower in skill.get("description", "").lower():
                score += 10
            if query_lower in skill.get("trigger", "").lower():
                score += 15
            for tag in skill.get("tags", []):
                if query_lower in tag.lower():
                    score += 5

            if score > 0:
                skill_copy = dict(skill)
                skill_copy["relevance_score"] = score
                scored.append(skill_copy)

        scored.sort(key=lambda x: -x["relevance_score"])
        return scored[:top_k]

    def list_all(self, enabled_only: bool = False) -> List[Dict[str, Any]]:
        """List all registered skills."""
        if enabled_only:
            return [s for s in self.skills.values() if s.get("enabled", True)]
        return list(self.skills.values())

    def enable(self, skill_id: str) -> bool:
        """Enable a skill."""
        if skill_id in self.skills:
            self.skills[skill_id]["enabled"] = True
            self._save()
            return True
        return False

    def disable(self, skill_id: str) -> bool:
        """Disable a skill."""
        if skill_id in self.skills:
            self.skills[skill_id]["enabled"] = False
            self._save()
            return True
        return False

    def record_usage(self, skill_id: str) -> None:
        """Record skill usage."""
        if skill_id in self.skills:
            self.skills[skill_id]["usage_count"] = (
                self.skills[skill_id].get("usage_count", 0) + 1
            )
            self.skills[skill_id]["last_used"] = datetime.now().isoformat()

    def get_handler(self, skill_id: str) -> Optional[Callable]:
        """Get the handler callable for a skill."""
        return self.handlers.get(skill_id)

    def get_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        all_skills = list(self.skills.values())
        total_usage = sum(s.get("usage_count", 0) for s in all_skills)
        return {
            "total_skills": len(all_skills),
            "enabled": sum(1 for s in all_skills if s.get("enabled", True)),
            "disabled": sum(1 for s in all_skills if not s.get("enabled", True)),
            "total_usage": total_usage,
            "top_skills": sorted(all_skills, key=lambda s: -s.get("usage_count", 0))[
                :5
            ],
        }

    def _save(self) -> None:
        registry_file = self.storage_dir / "registry.json"
        with open(registry_file, "w", encoding="utf-8") as f:
            json.dump(self.skills, f, ensure_ascii=False, indent=2)

    def _load(self) -> None:
        registry_file = self.storage_dir / "registry.json"
        if registry_file.exists():
            with open(registry_file, "r", encoding="utf-8") as f:
                self.skills = json.load(f)
