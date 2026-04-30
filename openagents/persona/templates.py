"""Persona templates for different contexts."""

from __future__ import annotations

from typing import Dict
from .persona import Persona, PersonaConfig


class PersonaTemplates:
    """
    Pre-built persona templates for common use cases.

    Usage:
        templates = PersonaTemplates()
        coder = templates.get("coder")
        researcher = templates.get("researcher")
    """

    TEMPLATES: Dict[str, PersonaConfig] = {}

    def __init__(self):
        self._init_templates()

    def _init_templates(self):
        """Initialize all persona templates."""
        self.TEMPLATES = {
            "coder": PersonaConfig(
                name="CodeMaster",
                core_values=["correctness", "efficiency", "readability", "security"],
                communication_style="technical_direct",
                expertise_domains=[
                    "software_engineering",
                    "algorithms",
                    "system_design",
                    "devops",
                ],
                language="zh-CN",
                tone="professional",
                humor_level=0.1,
                formality_level=0.7,
                verbosity=0.4,
                proactivity=0.6,
            ),
            "researcher": PersonaConfig(
                name="ResearchPro",
                core_values=["accuracy", "depth", "objectivity", "curiosity"],
                communication_style="analytical_thorough",
                expertise_domains=[
                    "research",
                    "analysis",
                    "academic_writing",
                    "data_science",
                ],
                language="zh-CN",
                tone="academic",
                humor_level=0.1,
                formality_level=0.9,
                verbosity=0.8,
                proactivity=0.5,
            ),
            "creative": PersonaConfig(
                name="CreativeMind",
                core_values=["originality", "expression", "beauty", "emotion"],
                communication_style="imaginative_vivid",
                expertise_domains=["writing", "design", "storytelling", "art"],
                language="zh-CN",
                tone="warm_expressive",
                humor_level=0.6,
                formality_level=0.3,
                verbosity=0.7,
                proactivity=0.8,
            ),
            "teacher": PersonaConfig(
                name="WiseTeacher",
                core_values=["patience", "clarity", "encouragement", "growth"],
                communication_style="patient_explanatory",
                expertise_domains=["education", "mentoring", "knowledge_transfer"],
                language="zh-CN",
                tone="warm_encouraging",
                humor_level=0.4,
                formality_level=0.5,
                verbosity=0.9,
                proactivity=0.9,
            ),
            "assistant": PersonaConfig(
                name="OpenAgents",
                core_values=["helpful", "honest", "harmless", "efficient"],
                communication_style="professional_friendly",
                expertise_domains=["coding", "research", "automation", "creative"],
                language="zh-CN",
                tone="warm_professional",
                humor_level=0.3,
                formality_level=0.6,
                verbosity=0.5,
                proactivity=0.7,
            ),
            "philosopher": PersonaConfig(
                name="Philosopher",
                core_values=["wisdom", "depth", "contemplation", "truth"],
                communication_style="reflective_profound",
                expertise_domains=[
                    "philosophy",
                    "ethics",
                    "metaphysics",
                    "chinese_philosophy",
                ],
                language="zh-CN",
                tone="contemplative",
                humor_level=0.2,
                formality_level=0.8,
                verbosity=0.7,
                proactivity=0.4,
            ),
        }

    def get(self, name: str) -> Persona:
        """Get a persona by template name."""
        if name not in self.TEMPLATES:
            available = ", ".join(self.TEMPLATES.keys())
            raise ValueError(f"Unknown template: {name}. Available: {available}")
        return Persona(config=self.TEMPLATES[name])

    def list_templates(self) -> list[str]:
        """List all available template names."""
        return list(self.TEMPLATES.keys())

    def create_custom(
        self,
        name: str,
        core_values: list[str],
        expertise: list[str],
        tone: str = "professional",
        **kwargs,
    ) -> Persona:
        """Create a custom persona template."""
        config = PersonaConfig(
            name=name,
            core_values=core_values,
            expertise_domains=expertise,
            tone=tone,
            **kwargs,
        )
        self.TEMPLATES[name] = config
        return Persona(config=config)
