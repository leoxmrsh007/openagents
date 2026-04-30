"""Unified message format for all channels."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional, Any
from datetime import datetime


class MessageType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    COMMAND = "command"
    SYSTEM = "system"


@dataclass
class ChannelMessage:
    """
    Unified message format across all channels.

    Normalizes messages from Feishu, Telegram, CLI, Web into a common format.
    """

    channel: str  # "feishu", "telegram", "cli", "web"
    user_id: str
    content: str
    message_type: MessageType = MessageType.TEXT
    message_id: str = ""
    thread_id: Optional[str] = None
    attachments: list[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def is_command(self) -> bool:
        return self.content.startswith("/")

    def get_command(self) -> tuple[str, str]:
        """Parse command and arguments."""
        if not self.is_command():
            return "", self.content
        parts = self.content.split(" ", 1)
        return parts[0], parts[1] if len(parts) > 1 else ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "channel": self.channel,
            "user_id": self.user_id,
            "content": self.content,
            "message_type": self.message_type.value,
            "message_id": self.message_id,
            "thread_id": self.thread_id,
            "attachments": self.attachments,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChannelMessage":
        return cls(
            channel=data["channel"],
            user_id=data["user_id"],
            content=data["content"],
            message_type=MessageType(data.get("message_type", "text")),
            message_id=data.get("message_id", ""),
            thread_id=data.get("thread_id"),
            attachments=data.get("attachments", []),
            metadata=data.get("metadata", {}),
            timestamp=data.get("timestamp", datetime.now().isoformat()),
        )
