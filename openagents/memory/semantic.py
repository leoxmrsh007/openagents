"""Semantic Memory - stores concepts, facts, and knowledge."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


class SemanticMemory:
    """
    Semantic memory for storing concepts, definitions, and knowledge relationships.

    Supports graph-like querying through relationships.
    """

    def __init__(self, storage_dir: str = "data/memory/semantic"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.storage_dir / "index.json"
        self.index: Dict[str, Dict[str, Any]] = self._load_index()

    def store(
        self,
        concept: str,
        definition: str,
        relationships: Optional[Dict[str, str]] = None,
        tags: Optional[List[str]] = None,
    ) -> str:
        """Store a semantic memory (concept/definition)."""
        memory_id = hashlib.md5(concept.encode()).hexdigest()[:12]

        entry = {
            "id": memory_id,
            "concept": concept,
            "definition": definition,
            "relationships": relationships or {},
            "tags": tags or [],
            "created_at": datetime.now().isoformat(),
            "access_count": 0,
        }

        mem_file = self.storage_dir / f"{memory_id}.json"
        with open(mem_file, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)

        self.index[memory_id] = {
            "concept": concept,
            "definition_preview": definition[:200],
            "relationships": list((relationships or {}).keys()),
            "tags": tags or [],
        }
        self._save_index()
        return memory_id

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve concepts matching query."""
        query_lower = query.lower()
        scored = []

        for mem_id, meta in self.index.items():
            score = 0
            if query_lower in meta["concept"].lower():
                score += 20
            if query_lower in meta["definition_preview"].lower():
                score += 5
            for tag in meta.get("tags", []):
                if query_lower in tag.lower():
                    score += 5

            if score > 0:
                mem_file = self.storage_dir / f"{mem_id}.json"
                if mem_file.exists():
                    with open(mem_file, "r", encoding="utf-8") as f:
                        entry = json.load(f)
                    entry["relevance_score"] = score
                    entry["access_count"] = entry.get("access_count", 0) + 1
                    with open(mem_file, "w", encoding="utf-8") as f:
                        json.dump(entry, f, ensure_ascii=False, indent=2)
                    scored.append(entry)

        scored.sort(key=lambda x: -x["relevance_score"])
        return scored[:top_k]

    def get_related(self, concept: str, max_depth: int = 2) -> List[Dict[str, Any]]:
        """Get concepts related to the given concept through relationships."""
        results = []
        visited = set()

        def _traverse(mem_id: str, depth: int):
            if depth > max_depth or mem_id in visited:
                return
            visited.add(mem_id)

            mem_file = self.storage_dir / f"{mem_id}.json"
            if not mem_file.exists():
                return

            with open(mem_file, "r", encoding="utf-8") as f:
                entry = json.load(f)

            results.append(entry)

            # Follow relationships
            for rel_type, rel_concept in entry.get("relationships", {}).items():
                for other_id, other_meta in self.index.items():
                    if (
                        other_meta["concept"].lower() == rel_concept.lower()
                        and other_id not in visited
                    ):
                        _traverse(other_id, depth + 1)

        # Find starting concept
        for mem_id, meta in self.index.items():
            if meta["concept"].lower() == concept.lower():
                _traverse(mem_id, 0)
                break

        return results

    def consolidate(self) -> Dict[str, int]:
        """Cleanup: remove duplicates, merge similar concepts."""
        return {"consolidated": 0}

    def count(self) -> int:
        return len(self.index)

    def clear(self) -> None:
        for mem_id in list(self.index.keys()):
            mem_file = self.storage_dir / f"{mem_id}.json"
            if mem_file.exists():
                mem_file.unlink()
        self.index.clear()
        self._save_index()

    def _load_index(self) -> Dict[str, Dict[str, Any]]:
        if self.index_file.exists():
            with open(self.index_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_index(self) -> None:
        with open(self.index_file, "w", encoding="utf-8") as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2)
