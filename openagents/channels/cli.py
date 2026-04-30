"""CLI Channel - terminal-based interaction."""

from __future__ import annotations

from typing import Optional
from .message import ChannelMessage


class CLICHannel:
    """
    CLI channel for terminal-based interaction.

    Provides readline-style input with history and auto-completion.
    """

    def __init__(self, prompt: str = "OpenAgents> "):
        self.prompt = prompt
        self.history: list[str] = []
        self.running = False

    async def start(self, handler) -> None:
        """Start the CLI loop."""
        self.running = True
        print("OpenAgents CLI - Type /help for commands, /exit to quit")
        print("-" * 50)

        while self.running:
            try:
                user_input = input(self.prompt).strip()
                if not user_input:
                    continue

                self.history.append(user_input)

                if user_input == "/exit":
                    print("Goodbye!")
                    self.running = False
                    break

                message = ChannelMessage(
                    channel="cli",
                    user_id="cli_user",
                    content=user_input,
                )
                response = await handler(message)
                print(response)

            except (KeyboardInterrupt, EOFError):
                print("\nGoodbye!")
                self.running = False
                break

    def get_history(self, limit: int = 20) -> list[str]:
        """Get command history."""
        return self.history[-limit:]
