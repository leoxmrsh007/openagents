"""OpenAgents - Super Agent Framework.

A unified super-agent system combining:
- OpenClaw (multi-channel routing)
- Claude Code patterns (tools/hooks/skills)
- OpenCode (lightweight local)
- claude-code-cn (multi-model Python)

Features:
- Unified persona system
- Long-term complex memory
- Self-evolution loop
- Multi-agent orchestration
- Global skills control
- Multi-channel sessions
- Local+cloud model fusion
- Deep logical reasoning
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Optional

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from openagents.core.config import OpenAgentsConfig
from openagents.core.engine import UnifiedEngine
from openagents.core.events import EventBus
from openagents.persona.persona import Persona
from openagents.persona.templates import PersonaTemplates
from openagents.persona.adaptive import AdaptivePersona
from openagents.memory.core import MemoryCore
from openagents.evolution.loop import EvolutionLoop
from openagents.orchestrator.coordinator import AgentCoordinator
from openagents.skills.registry import SkillRegistry
from openagents.skills.loader import SkillLoader
from openagents.skills.executor import SkillExecutor
from openagents.channels.manager import ChannelManager
from openagents.channels.cli import CLICHannel
from openagents.channels.message import ChannelMessage
from openagents.model_router.router import ModelRouter
from openagents.model_router.providers import ModelProvider, ProviderType
from openagents.reasoning.engine import ReasoningEngine


class OpenAgents:
    """
    The Super Agent - unified system combining all modules.

    Usage:
        agent = OpenAgents()
        await agent.initialize()
        response = await agent.process("帮我创建一个Python项目")
    """

    def __init__(self, config: Optional[OpenAgentsConfig] = None):
        self.config = config or OpenAgentsConfig()
        self.initialized = False

        # Core components
        self.engine: Optional[UnifiedEngine] = None
        self.events = EventBus()

        # Persona
        self.persona: Optional[Persona] = None
        self.adaptive_persona: Optional[AdaptivePersona] = None

        # Memory
        self.memory: Optional[MemoryCore] = None

        # Evolution
        self.evolution: Optional[EvolutionLoop] = None

        # Orchestrator
        self.coordinator: Optional[AgentCoordinator] = None

        # Skills
        self.skill_registry: Optional[SkillRegistry] = None
        self.skill_loader: Optional[SkillLoader] = None
        self.skill_executor: Optional[SkillExecutor] = None

        # Channels
        self.channel_manager: Optional[ChannelManager] = None

        # Model routing
        self.model_router: Optional[ModelRouter] = None

        # Reasoning
        self.reasoning: Optional[ReasoningEngine] = None

    async def initialize(self) -> None:
        """Initialize all subsystems."""
        print("=" * 60)
        print("  OpenAgents 超级Agent v0.1.0")
        print("=" * 60)

        # 1. Initialize persona
        print("\n[1/8] 初始化人格系统...")
        templates = PersonaTemplates()
        self.persona = templates.get(self.config.persona_template)
        self.adaptive_persona = AdaptivePersona(self.persona)
        print(f"  ✓ 人格: {self.persona.config.name}")

        # 2. Initialize memory
        print("\n[2/8] 初始化记忆系统...")
        self.memory = MemoryCore(data_dir=self.config.memory_dir)
        stats = self.memory.get_stats()
        print(f"  ✓ 情景记忆: {stats['episodic_count']}")
        print(f"  ✓ 语义记忆: {stats['semantic_count']}")
        print(f"  ✓ 程序记忆: {stats['procedural_count']}")

        # 3. Initialize evolution
        print("\n[3/8] 初始化自我进化系统...")
        self.evolution = EvolutionLoop(
            memory_core=self.memory,
            skill_registry=self.skill_registry,
        )
        print(f"  ✓ 进化循环已就绪")

        # 4. Initialize orchestrator
        print("\n[4/8] 初始化多Agent编排引擎...")
        self.coordinator = AgentCoordinator()
        status = self.coordinator.get_status()
        print(f"  ✓ 已注册Agent: {', '.join(status['agents'].values())}")

        # 5. Initialize skills
        print("\n[5/8] 初始化全局Skills系统...")
        self.skill_registry = SkillRegistry()
        self.skill_loader = SkillLoader(self.skill_registry)
        self.skill_executor = SkillExecutor(self.skill_registry)

        # Load skills from all sources
        loaded = self.skill_loader.load_shared_skills()
        print(f"  ✓ 已加载技能: {loaded}")

        # 6. Initialize channels
        print("\n[6/8] 初始化多渠道管理...")
        self.channel_manager = ChannelManager()
        for channel_name, channel_config in self.config.channels.items():
            if channel_config.get("enabled"):
                self.channel_manager.register_channel(channel_name, channel_config)
                print(f"  ✓ 渠道: {channel_name}")

        # 7. Initialize model router
        print("\n[7/8] 初始化模型路由...")
        providers = [
            ModelProvider(
                name="ollama",
                provider_type=ProviderType.OLLAMA,
                base_url="http://localhost:11434",
                priority=0,
            ),
        ]
        self.model_router = ModelRouter(providers=providers)
        print(f"  ✓ 模型路由已就绪")

        # 8. Initialize reasoning
        print("\n[8/8] 初始化推理引擎...")
        self.reasoning = ReasoningEngine()
        print(f"  ✓ 推理引擎已就绪")

        # Initialize LLM engine
        self.engine = UnifiedEngine()

        self.initialized = True
        print("\n" + "=" * 60)
        print("  OpenAgents 初始化完成!")
        print("=" * 60)

    async def process(self, user_input: str, channel: str = "cli") -> str:
        """
        Process user input through the full pipeline.

        Args:
            user_input: User's message.
            channel: Source channel.

        Returns:
            Agent response.
        """
        if not self.initialized:
            await self.initialize()

        # 1. Create message
        message = ChannelMessage(
            channel=channel,
            user_id=f"{channel}_user",
            content=user_input,
        )

        # 2. Retrieve relevant context from memory
        context = self.memory.get_context_summary(user_input) if self.memory else ""

        # 3. Generate system prompt from persona
        system_prompt = (
            self.persona.generate_system_prompt(context=context) if self.persona else ""
        )

        # 4. Select model
        model = (
            self.model_router.select_model(
                task_type="general",
                prefer_local=self.config.prefer_local,
            )
            if self.model_router
            else None
        )

        # 5. Process through engine
        if self.engine:
            response = self.engine.submit(user_input, system_prompt=system_prompt)
            result = response.content
        else:
            result = f"[模拟回复] 收到: {user_input}"

        # 6. Store to memory
        if self.memory:
            self.memory.store_episodic(
                content=user_input,
                context=f"channel={channel}",
                importance=0.5,
            )

        # 7. Record for evolution
        if self.evolution:
            self.evolution.record_interaction(
                user_input=user_input,
                agent_response=result,
                outcome="neutral",
            )

        # 8. Emit event
        self.events.emit(
            "message_processed",
            {
                "input": user_input,
                "output": result,
                "channel": channel,
            },
        )

        return result

    def get_status(self) -> dict:
        """Get full system status."""
        return {
            "initialized": self.initialized,
            "persona": self.persona.config.name if self.persona else None,
            "memory": self.memory.get_stats() if self.memory else {},
            "evolution": self.evolution.get_evolution_summary()
            if self.evolution
            else {},
            "orchestrator": self.coordinator.get_status() if self.coordinator else {},
            "skills": self.skill_registry.get_stats() if self.skill_registry else {},
            "channels": self.channel_manager.get_stats()
            if self.channel_manager
            else {},
            "model_router": self.model_router.get_stats() if self.model_router else {},
            "reasoning": self.reasoning.get_stats() if self.reasoning else {},
        }


async def main():
    """Main entry point for CLI mode."""
    agent = OpenAgents()
    await agent.initialize()

    cli = CLICHannel()

    async def handler(message: ChannelMessage) -> str:
        if message.is_command():
            cmd, args = message.get_command()
            if cmd == "/help":
                return "可用命令: /help, /status, /memory, /skills, /evolution, /exit"
            elif cmd == "/status":
                import json

                return json.dumps(agent.get_status(), ensure_ascii=False, indent=2)
            elif cmd == "/memory":
                return f"记忆统计: {agent.memory.get_stats()}"
            elif cmd == "/skills":
                return f"技能统计: {agent.skill_registry.get_stats()}"
            elif cmd == "/evolution":
                return f"进化状态: {agent.evolution.get_evolution_summary()}"
            else:
                return f"未知命令: {cmd}"

        return await agent.process(message.content, message.channel)

    await cli.start(handler)


if __name__ == "__main__":
    asyncio.run(main())
