"""Channel Manager - manages multiple communication channels."""

from __future__ import annotations

from typing import Dict, List, Optional, Any, Callable
from .message import ChannelMessage


class ChannelManager:
    """
    Manages multiple communication channels (Feishu, Telegram, CLI, Web).

    Provides unified message handling across all channels.
    """

    def __init__(self):
        self.channels: Dict[str, Any] = {}
        self.handlers: Dict[str, Callable] = {}
        self.message_log: List[ChannelMessage] = []

    def register_channel(self, name: str, config: Dict[str, Any]) -> None:
        """Register a channel with its configuration."""
        self.channels[name] = {
            "config": config,
            "enabled": config.get("enabled", True),
            "message_count": 0,
        }

    def register_handler(self, channel: str, handler: Callable) -> None:
        """Register a message handler for a channel."""
        self.handlers[channel] = handler

    async def process_message(self, message: ChannelMessage) -> str:
        """
        Process a message from any channel.

        Args:
            message: The incoming message.

        Returns:
            Response string.
        """
        self.message_log.append(message)
        if message.channel in self.channels:
            self.channels[message.channel]["message_count"] += 1

        handler = self.handlers.get(message.channel) or self.handlers.get("*")
        if handler:
            return await handler(message)
        return f"[{message.channel}] Message received: {message.content[:50]}..."

    def get_active_channels(self) -> List[str]:
        """List enabled channels."""
        return [name for name, ch in self.channels.items() if ch["enabled"]]

    def get_stats(self) -> Dict[str, Any]:
        """Get channel statistics."""
        return {
            "channels": {
                name: ch["message_count"] for name, ch in self.channels.items()
            },
            "total_messages": len(self.message_log),
            "active": self.get_active_channels(),
        }
