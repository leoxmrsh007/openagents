"""Memory Core - central manager for all memory types."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .episodic import EpisodicMemory
from .semantic import SemanticMemory
from .procedural import ProceduralMemory


class MemoryCore:
    """
    Central memory manager coordinating episodic, semantic, and procedural memory.

    Usage:
        memory = MemoryCore(data_dir="data/memory")
        memory.store_episodic("User asked about Python decorators")
        memory.store_semantic("Decorator", "A design pattern that wraps functions")
        memory.store_procedural("When user asks for code, provide example first")
        results = memory.retrieve("Python decorator")
    """

    def __init__(self, data_dir: str = "data/memory"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.episodic = EpisodicMemory(storage_dir=str(self.data_dir / "episodic"))
        self.semantic = SemanticMemory(storage_dir=str(self.data_dir / "semantic"))
        self.procedural = ProceduralMemory(
            storage_dir=str(self.data_dir / "procedural")
        )

        self.stats = {
            "total_stores": 0,
            "total_retrievals": 0,
            "last_access": None,
        }

    def store_episodic(
        self,
        content: str,
        context: Optional[str] = None,
        importance: float = 0.5,
        tags: Optional[List[str]] = None,
    ) -> str:
        """Store an episodic memory (event/session)."""
        memory_id = self.episodic.store(
            content, context=context, importance=importance, tags=tags
        )
        self.stats["total_stores"] += 1
        self.stats["last_access"] = datetime.now().isoformat()
        return memory_id

    def store_semantic(
        self,
        concept: str,
        definition: str,
        relationships: Optional[Dict[str, str]] = None,
        tags: Optional[List[str]] = None,
    ) -> str:
        """Store a semantic memory (fact/knowledge)."""
        memory_id = self.semantic.store(
            concept, definition, relationships=relationships, tags=tags
        )
        self.stats["total_stores"] += 1
        self.stats["last_access"] = datetime.now().isoformat()
        return memory_id

    def store_procedural(
        self,
        trigger: str,
        action: str,
        success_rate: float = 1.0,
        tags: Optional[List[str]] = None,
    ) -> str:
        """Store a procedural memory (learned pattern/skill)."""
        memory_id = self.procedural.store(
            trigger, action, success_rate=success_rate, tags=tags
        )
        self.stats["total_stores"] += 1
        self.stats["last_access"] = datetime.now().isoformat()
        return memory_id

    def retrieve(
        self,
        query: str,
        memory_types: Optional[List[str]] = None,
        top_k: int = 5,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Retrieve memories across all types.

        Args:
            query: Search query.
            memory_types: Which types to search ['episodic', 'semantic', 'procedural'].
                         Defaults to all.
            top_k: Number of results per type.

        Returns:
            Dict mapping memory type to list of results.
        """
        types = memory_types or ["episodic", "semantic", "procedural"]
        results = {}
        self.stats["total_retrievals"] += 1
        self.stats["last_access"] = datetime.now().isoformat()

        if "episodic" in types:
            results["episodic"] = self.episodic.retrieve(query, top_k=top_k)
        if "semantic" in types:
            results["semantic"] = self.semantic.retrieve(query, top_k=top_k)
        if "procedural" in types:
            results["procedural"] = self.procedural.retrieve(query, top_k=top_k)

        return results

    def get_context_summary(self, query: str, max_tokens: int = 500) -> str:
        """
        Get a consolidated context summary for LLM prompt enrichment.

        Args:
            query: Current user query.
            max_tokens: Approximate max length of summary.

        Returns:
            Formatted context string for system prompt.
        """
        results = self.retrieve(query, top_k=3)

        parts = []

        if results.get("procedural"):
            parts.append("## 已学习的模式")
            for m in results["procedural"][:2]:
                parts.append(f"- {m['trigger']} → {m['action']}")

        if results.get("semantic"):
            parts.append("## 相关知识")
            for m in results["semantic"][:2]:
                parts.append(f"- {m['concept']}: {m['definition'][:100]}")

        if results.get("episodic"):
            parts.append("## 相关历史")
            for m in results["episodic"][:2]:
                parts.append(f"- {m['content'][:100]}")

        return "\n".join(parts)

    def consolidate(self) -> Dict[str, int]:
        """
        Run memory consolidation: move important short-term to long-term, decay old memories.

        Returns:
            Stats about consolidation.
        """
        consolidated = self.episodic.consolidate()
        self.semantic.consolidate()
        self.procedural.consolidate()
        return consolidated

    def get_stats(self) -> Dict[str, Any]:
        """Get memory system statistics."""
        return {
            **self.stats,
            "episodic_count": self.episodic.count(),
            "semantic_count": self.semantic.count(),
            "procedural_count": self.procedural.count(),
        }

    def clear(self) -> None:
        """Clear all memories."""
        self.episodic.clear()
        self.semantic.clear()
        self.procedural.clear()
        self.stats = {"total_stores": 0, "total_retrievals": 0, "last_access": None}
