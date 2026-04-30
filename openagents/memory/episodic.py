"""Episodic Memory - stores events and sessions."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime


class EpisodicMemory:
    """
    Episodic memory for storing events, sessions, and interactions.

    Memories are stored with timestamps, context, importance scores, and tags.
    Supports retrieval by query, time, and importance.
    """

    def __init__(self, storage_dir: str = "data/memory/episodic"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.storage_dir / "index.json"
        self.index: Dict[str, Dict[str, Any]] = self._load_index()

    def store(
        self,
        content: str,
        context: Optional[str] = None,
        importance: float = 0.5,
        tags: Optional[List[str]] = None,
    ) -> str:
        """Store an episodic memory."""
        memory_id = hashlib.md5(
            f"{content}{datetime.now().isoformat()}".encode()
        ).hexdigest()[:12]

        entry = {
            "id": memory_id,
            "content": content,
            "context": context or "",
            "importance": importance,
            "tags": tags or [],
            "created_at": datetime.now().isoformat(),
            "accessed_at": datetime.now().isoformat(),
            "access_count": 0,
            "consolidated": False,
        }

        # Save individual memory file
        mem_file = self.storage_dir / f"{memory_id}.json"
        with open(mem_file, "w", encoding="utf-8") as f:
            json.dump(entry, f, ensure_ascii=False, indent=2)

        # Update index
        self.index[memory_id] = {
            "content_preview": content[:200],
            "importance": importance,
            "tags": tags or [],
            "created_at": entry["created_at"],
        }
        self._save_index()

        return memory_id

    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve memories matching query (keyword + importance weighted)."""
        query_lower = query.lower()
        scored = []

        for mem_id, meta in self.index.items():
            score = 0
            # Keyword matching
            if query_lower in meta["content_preview"].lower():
                score += 10
            for tag in meta.get("tags", []):
                if query_lower in tag.lower():
                    score += 5
            # Importance bonus
            score += meta["importance"] * 3

            if score > 0:
                # Load full memory
                mem_file = self.storage_dir / f"{mem_id}.json"
                if mem_file.exists():
                    with open(mem_file, "r", encoding="utf-8") as f:
                        entry = json.load(f)
                    entry["relevance_score"] = score
                    entry["access_count"] = entry.get("access_count", 0) + 1
                    entry["accessed_at"] = datetime.now().isoformat()
                    # Update file
                    with open(mem_file, "w", encoding="utf-8") as f:
                        json.dump(entry, f, ensure_ascii=False, indent=2)
                    scored.append(entry)

        scored.sort(key=lambda x: -x["relevance_score"])
        return scored[:top_k]

    def consolidate(self, importance_threshold: float = 0.7) -> Dict[str, int]:
        """Mark high-importance memories as consolidated."""
        consolidated = 0
        for mem_id, meta in self.index.items():
            if meta["importance"] >= importance_threshold:
                mem_file = self.storage_dir / f"{mem_id}.json"
                if mem_file.exists():
                    with open(mem_file, "r", encoding="utf-8") as f:
                        entry = json.load(f)
                    if not entry.get("consolidated"):
                        entry["consolidated"] = True
                        with open(mem_file, "w", encoding="utf-8") as f:
                            json.dump(entry, f, ensure_ascii=False, indent=2)
                        consolidated += 1
        return {"consolidated": consolidated}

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
