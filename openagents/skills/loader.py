"""Skill Loader - loads skills from various sources."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Any

from .registry import SkillRegistry


class SkillLoader:
    """
    Loads skills from multiple sources:
    - Local skill files
    - Shared skill directories
    - External skill packages
    """

    def __init__(self, registry: SkillRegistry):
        self.registry = registry

    def load_from_directory(self, skills_dir: str) -> int:
        """Load all skill JSON files from a directory."""
        count = 0
        skills_path = Path(skills_dir)
        if not skills_path.exists():
            return 0

        for skill_file in skills_path.glob("*.json"):
            try:
                with open(skill_file, "r", encoding="utf-8") as f:
                    skill_def = json.load(f)
                self.registry.register(skill_def)
                count += 1
            except Exception as e:
                print(f"[SkillLoader] Failed to load {skill_file}: {e}")

        return count

    def load_from_paths(self, paths: List[str]) -> int:
        """Load skills from multiple directories."""
        total = 0
        for path in paths:
            total += self.load_from_directory(path)
        return total

    def load_builtin_skills(self) -> int:
        """Load built-in skills from the default location."""
        builtin_dir = (
            Path(__file__).parent.parent.parent / "data" / "skills" / "builtin"
        )
        return self.load_from_directory(str(builtin_dir))

    def load_shared_skills(self) -> int:
        """Load shared skills from common directories."""
        shared_paths = [
            str(Path.home() / ".ai-agents" / "skills"),
            str(Path.home() / ".openclaw" / "skills"),
            str(Path.home() / ".claude" / "skills"),
        ]
        return self.load_from_paths(shared_paths)
