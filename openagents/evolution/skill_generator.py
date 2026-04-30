"""Skill Generator - creates new skills from patterns."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


class SkillGenerator:
    """
    Generates reusable skills from extracted patterns.

    Converts high-success patterns into structured skill definitions
    that can be registered in the skill registry.
    """

    def __init__(self, skills_dir: str = "data/skills/generated"):
        self.skills_dir = Path(skills_dir)
        self.skills_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, patterns: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate skills from patterns.

        Args:
            patterns: List of patterns from PatternExtractor.

        Returns:
            List of generated skill definitions.
        """
        skills = []
        for pattern in patterns:
            if pattern.get("success_rate", 0) < 0.7:
                continue

            skill = self._pattern_to_skill(pattern)
            if skill:
                skills.append(skill)
                self._save_skill(skill)

        return skills

    def _pattern_to_skill(self, pattern: Dict[str, Any]) -> Dict[str, Any]:
        """Convert a pattern to a skill definition."""
        skill_id = hashlib.md5(
            f"{pattern['trigger']}{pattern['action']}".encode()
        ).hexdigest()[:12]

        return {
            "id": skill_id,
            "name": self._generate_name(pattern),
            "description": f"Auto-generated from pattern: {pattern['trigger']}",
            "trigger": pattern["trigger"],
            "action": pattern["action"],
            "tags": pattern.get("tags", []),
            "success_rate": pattern.get("success_rate", 0.5),
            "frequency": pattern.get("frequency", 0),
            "created_at": datetime.now().isoformat(),
            "source": "evolution",
            "version": 1,
        }

    def _generate_name(self, pattern: Dict[str, Any]) -> str:
        """Generate a human-readable skill name from pattern."""
        ptype = pattern.get("type", "unknown")
        trigger = pattern.get("trigger", "")

        name_map = {
            "question_pattern": "回答{qtype}问题",
            "response_pattern": "{strategy}回复策略",
            "intent_pattern": "{intent}模式处理",
            "tool_pattern": "{tool}工具使用",
        }

        template = name_map.get(ptype, "自动技能_{id}")
        # Extract key info from trigger
        if "how_to" in trigger:
            return template.format(qtype="操作指南")
        elif "what_is" in trigger:
            return template.format(qtype="定义解释")
        elif "code_example" in trigger:
            return template.format(strategy="代码示例")
        elif "step_by_step" in trigger:
            return template.format(strategy="分步指导")
        elif "coding" in trigger:
            return template.format(intent="编程开发")
        elif "research" in trigger:
            return template.format(intent="研究分析")
        else:
            return f"技能_{pattern.get('tags', ['unknown'])[0]}"

    def _save_skill(self, skill: Dict[str, Any]) -> None:
        """Save skill to file."""
        skill_file = self.skills_dir / f"{skill['id']}.json"
        with open(skill_file, "w", encoding="utf-8") as f:
            json.dump(skill, f, ensure_ascii=False, indent=2)

    def load_skill(self, skill_id: str) -> Dict[str, Any] | None:
        """Load a skill by ID."""
        skill_file = self.skills_dir / f"{skill_id}.json"
        if skill_file.exists():
            with open(skill_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def list_skills(self) -> List[Dict[str, Any]]:
        """List all generated skills."""
        skills = []
        for skill_file in self.skills_dir.glob("*.json"):
            with open(skill_file, "r", encoding="utf-8") as f:
                skills.append(json.load(f))
        skills.sort(key=lambda s: -s.get("success_rate", 0))
        return skills
