"""Unified LLM Engine - integrates with claude-code-cn's unified_engine pattern."""

from __future__ import annotations

import os
import json
from pathlib import Path
from typing import Dict, List, Optional, Any, Generator
from dataclasses import dataclass, field


@dataclass
class LLMResponse:
    content: str = ""
    model_used: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    stop_reason: str = "completed"


class UnifiedEngine:
    """
    Unified LLM engine that wraps the claude-code-cn unified_engine pattern.

    Provides a single interface for all model providers with automatic fallback.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.messages: List[Dict[str, str]] = []
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.models = self._load_models()

    def _load_models(self) -> Dict[str, Any]:
        """Load model configuration from environment and config."""
        models = {}

        # Ollama (local)
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        ollama_model = os.getenv("OLLAMA_MODEL", "gemma4:26b")
        models["ollama"] = {
            "type": "ollama",
            "base_url": ollama_url,
            "model": ollama_model,
            "priority": 0,
        }

        # Anthropic
        anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
        if anthropic_key:
            models["anthropic"] = {
                "type": "anthropic",
                "api_key": anthropic_key,
                "model": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929"),
                "base_url": os.getenv(
                    "ANTHROPIC_BASE_URL", "https://api.anthropic.com"
                ),
                "priority": 1,
            }

        # OpenRouter
        openrouter_key = os.getenv("OPENROUTER_API_KEY", "")
        if openrouter_key:
            models["openrouter"] = {
                "type": "openrouter",
                "api_key": openrouter_key,
                "model": os.getenv("OPENROUTER_MODEL", "qwen/qwen3-32b-instruct:free"),
                "base_url": os.getenv(
                    "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
                ),
                "priority": 2,
            }

        return models

    def submit(self, prompt: str, system_prompt: Optional[str] = None) -> LLMResponse:
        """Submit a prompt with automatic fallback."""
        self.messages.append({"role": "user", "content": prompt})

        enabled = sorted(
            [m for m in self.models.values()],
            key=lambda m: m.get("priority", 99),
        )

        for model in enabled:
            try:
                if model["type"] == "ollama":
                    return self._call_ollama(model, prompt, system_prompt)
                elif model["type"] == "anthropic":
                    return self._call_anthropic(model, prompt, system_prompt)
                elif model["type"] == "openrouter":
                    return self._call_openrouter(model, prompt, system_prompt)
            except Exception as e:
                print(f"[Engine] Model {model['type']} failed: {e}")
                continue

        return LLMResponse(content="所有模型调用失败", stop_reason="error")

    def _call_ollama(
        self, model: Dict, prompt: str, system_prompt: Optional[str]
    ) -> LLMResponse:
        """Call Ollama API."""
        import requests

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.extend(self.messages)

        resp = requests.post(
            f"{model['base_url']}/api/chat",
            json={"model": model["model"], "messages": messages, "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()

        content = data.get("message", {}).get("content", "")
        self.messages.append({"role": "assistant", "content": content})

        return LLMResponse(
            content=content,
            model_used=model["model"],
            input_tokens=data.get("prompt_eval_count", 0),
            output_tokens=data.get("eval_count", 0),
        )

    def _call_anthropic(
        self, model: Dict, prompt: str, system_prompt: Optional[str]
    ) -> LLMResponse:
        """Call Anthropic API."""
        import requests

        headers = {
            "x-api-key": model["api_key"],
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }

        messages = [{"role": m["role"], "content": m["content"]} for m in self.messages]
        payload = {"model": model["model"], "max_tokens": 4096, "messages": messages}
        if system_prompt:
            payload["system"] = system_prompt

        resp = requests.post(
            f"{model['base_url']}/v1/messages",
            headers=headers,
            json=payload,
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()

        content = ""
        for block in data.get("content", []):
            if block.get("type") == "text":
                content += block.get("text", "")

        self.messages.append({"role": "assistant", "content": content})
        usage = data.get("usage", {})

        return LLMResponse(
            content=content,
            model_used=model["model"],
            input_tokens=usage.get("input_tokens", 0),
            output_tokens=usage.get("output_tokens", 0),
        )

    def _call_openrouter(
        self, model: Dict, prompt: str, system_prompt: Optional[str]
    ) -> LLMResponse:
        """Call OpenRouter API."""
        import requests

        headers = {
            "Authorization": f"Bearer {model['api_key']}",
            "Content-Type": "application/json",
        }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.extend(self.messages)

        resp = requests.post(
            f"{model['base_url']}/chat/completions",
            headers=headers,
            json={"model": model["model"], "messages": messages, "max_tokens": 4096},
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()

        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        self.messages.append({"role": "assistant", "content": content})
        usage = data.get("usage", {})

        return LLMResponse(
            content=content,
            model_used=model["model"],
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
        )

    def clear_history(self) -> None:
        self.messages.clear()
        self.total_input_tokens = 0
        self.total_output_tokens = 0

    def get_usage_summary(self) -> Dict[str, int]:
        return {
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
        }
