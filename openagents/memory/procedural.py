"""Procedural Memory - stores learned patterns and skills."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


class ProceduralMemory:
    """
    Procedural memory for storing learned patterns, skills, and behavioral rules.

    Each entry has a trigger condition, action, and success rate that auto-updates.
    """

    def __init__(self, storage_dir: str = "data/memory/procedural"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.storage_dir / "index.json"
        self.index: Dict[str, Dict[str, Any]] = self._load_index()

    def store(
        self,
        trigger: str,
        action: str,
        success_rate: float = 1.0,
        tags: Optional[List[str]] = None,
    ) -> str:
        """Store a procedural memory (pattern/skill)."""
        memory_id = hashlib.md5(f"{trigger}{action}".encode()).hexdigest()[:12]

        entry = {
            "id": memory_id,
            "trigger": trigger,
            "action": action,
            "success_rate": success_rate,
            "usage_count": 0,
            "success_count": 0,
            "tags": tags or [],
            "created_at": datetime.now().isoformat(),
            "last_used": None,
        }

        mem_file = self.storage_dir / f"{memory_id}.json"
        with open(mem_file, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)

        self.index[memory_id] = {
            "trigger_preview": trigger[:100],
            "action_preview": action[:100],
            "success_rate": success_rate,
            "usage_count": 0,
            "tags": tags or [],
        }
        self._save_index()
        return memory_id

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve patterns matching query, sorted by success rate."""
        query_lower = query.lower()
        scored = []

        for mem_id, meta in self.index.items():
            score = 0
            if query_lower in meta["trigger_preview"].lower():
                score += 10
            if query_lower in meta["action_preview"].lower():
                score += 5
            for tag in meta.get("tags", []):
                if query_lower in tag.lower():
                    score += 5

            if score > 0:
                mem_file = self.storage_dir / f"{mem_id}.json"
                if mem_file.exists():
                    with open(mem_file, "r", encoding="utf-8") as f:
                        entry = json.load(f)
                    # Combine relevance with success rate
                    entry["relevance_score"] = score + entry["success_rate"] * 10
                    scored.append(entry)

        scored.sort(key=lambda x: -x["relevance_score"])
        return scored[:top_k]

    def update_success(self, memory_id: str, success: bool) -> bool:
        """Update the success rate of a procedural memory."""
        mem_file = self.storage_dir / f"{memory_id}.json"
        if not mem_file.exists():
            return False

        with open(mem_file, "r", encoding="utf-8") as f:
            entry = json.load(f)

        entry["usage_count"] += 1
        if success:
            entry["success_count"] += 1
        entry["last_used"] = datetime.now().isoformat()

        # Update success rate with exponential moving average
        alpha = 0.3
        current_rate = entry["success_rate"]
        new_outcome = 1.0 if success else 0.0
        entry["success_rate"] = current_rate * (1 - alpha) + new_outcome * alpha

        with open(mem_file, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)

        # Update index
        if memory_id in self.index:
            self.index[memory_id]["success_rate"] = entry["success_rate"]
            self.index[memory_id]["usage_count"] = entry["usage_count"]
            self._save_index()

        return True

    def get_top_patterns(
        self, min_usage: int = 1, top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """Get most successful and frequently used patterns."""
        patterns = []
        for mem_id, meta in self.index.items():
            if meta["usage_count"] >= min_usage:
                mem_file = self.storage_dir / f"{mem_id}.json"
                if mem_file.exists():
                    with open(mem_file, "r", encoding="utf-8") as f:
                        entry = json.load(f)
                    patterns.append(entry)

        # Sort by success_rate * usage_count (effectiveness score)
        patterns.sort(key=lambda x: -(x["success_rate"] * x["usage_count"]))
        return patterns[:top_k]

    def consolidate(self) -> Dict[str, int]:
        """Remove low-success patterns."""
        removed = 0
        for mem_id in list(self.index.keys()):
            if (
                self.index[mem_id]["usage_count"] > 5
                and self.index[mem_id]["success_rate"] < 0.3
            ):
                mem_file = self.storage_dir / f"{mem_id}.json"
                if mem_file.exists():
                    mem_file.unlink()
                del self.index[mem_id]
                removed += 1
        self._save_index()
        return {"removed": removed}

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
