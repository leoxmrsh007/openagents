# OpenAgents 超级Agent统一架构

## 愿景
拥有最强统一人格、长期复杂记忆、主动自我进化、深度逻辑推理、多agent编排、全局控制skills、开发多元、多渠道会话，本地云端融合、开放多元的超级agent。

## 架构总览

```
openagents/
├── README.md                    # 项目说明
├── pyproject.toml               # 项目配置
├── config/
│   └── openagents.yaml          # 主配置文件
├── openagents/
│   ├── __init__.py
│   ├── main.py                  # 主入口
│   │
│   ├── core/                    # 核心基础设施
│   │   ├── __init__.py
│   │   ├── engine.py            # 统一LLM引擎 (复用claude-code-cn unified_engine)
│   │   ├── config.py            # 配置管理
│   │   └── events.py            # 事件总线
│   │
│   ├── persona/                 # 统一人格系统
│   │   ├── __init__.py
│   │   ├── persona.py           # 核心人格类
│   │   ├── traits.py            # 人格特质系统
│   │   ├── adaptive.py          # 自适应人格
│   │   └── templates.py         # 人格模板
│   │
│   ├── memory/                  # 长期复杂记忆系统
│   │   ├── __init__.py
│   │   ├── core.py              # 记忆核心
│   │   ├── episodic.py          # 情景记忆
│   │   ├── semantic.py          # 语义记忆
│   │   ├── procedural.py        # 程序记忆
│   │   ├── vector_store.py      # 向量存储
│   │   └── consolidation.py     # 记忆巩固
│   │
│   ├── evolution/               # 自我进化系统
│   │   ├── __init__.py
│   │   ├── loop.py              # 进化循环
│   │   ├── pattern_extractor.py # 模式提取
│   │   ├── skill_generator.py   # 技能生成
│   │   └── feedback.py          # 反馈学习
│   │
│   ├── orchestrator/            # 多Agent编排引擎
│   │   ├── __init__.py
│   │   ├── coordinator.py       # 协调器
│   │   ├── agent.py             # Agent定义
│   │   ├── planner.py           # 任务规划
│   │   └── router.py            # 任务路由
│   │
│   ├── skills/                  # 全局Skills控制
│   │   ├── __init__.py
│   │   ├── registry.py          # 技能注册表
│   │   ├── loader.py            # 技能加载器
│   │   ├── executor.py          # 技能执行器
│   │   └── marketplace.py       # 技能市场
│   │
│   ├── channels/                # 多渠道会话管理
│   │   ├── __init__.py
│   │   ├── manager.py           # 渠道管理器
│   │   ├── feishu.py            # 飞书渠道
│   │   ├── telegram.py          # Telegram渠道
│   │   ├── cli.py               # CLI渠道
│   │   ├── web.py               # Web渠道
│   │   └── message.py           # 统一消息格式
│   │
│   ├── model_router/            # 本地云端融合模型路由
│   │   ├── __init__.py
│   │   ├── router.py            # 模型路由器
│   │   ├── providers.py         # 提供商抽象
│   │   ├── fallback.py          # 降级策略
│   │   └── cost_optimizer.py    # 成本优化
│   │
│   ├── reasoning/               # 深度逻辑推理引擎
│   │   ├── __init__.py
│   │   ├── engine.py            # 推理引擎
│   │   ├── chain.py             # 推理链
│   │   ├── tree.py              # 推理树
│   │   └── validator.py         # 推理验证
│   │
│   ├── tools/                   # 工具系统 (复用claude-code-cn core/tools/)
│   │   ├── __init__.py
│   │   ├── base.py              # 工具基类
│   │   ├── registry.py          # 工具注册表
│   │   ├── file_tools.py        # 文件工具
│   │   ├── shell_tools.py       # Shell工具
│   │   ├── web_tools.py         # 网络工具
│   │   └── messaging_tools.py   # 消息工具
│   │
│   └── hooks/                   # Hook机制 (复用claude-code-cn core/hooks.py)
│       ├── __init__.py
│       ├── system.py            # Hook系统
│       └── builtin.py           # 内置Hook
│
├── data/                        # 数据目录
│   ├── persona/                 # 人格数据
│   ├── memory/                  # 记忆数据
│   ├── skills/                  # 技能数据
│   └── sessions/                # 会话数据
│
└── tests/                       # 测试
```

## 核心设计原则

1. **统一人格**: 单一Persona实例贯穿所有交互渠道，保持一致性
2. **记忆分层**: 情景(事件)、语义(知识)、程序(技能)三层记忆
3. **自我进化**: 从交互中学习，自动生成新技能，优化行为模式
4. **多Agent编排**: 主Agent协调多个专业子Agent
5. **全局Skills**: 统一技能注册表，跨渠道共享
6. **渠道融合**: 飞书/Telegram/CLI/Web统一消息格式
7. **模型路由**: 本地优先，云端补充，自动降级
8. **深度推理**: 链式推理+树状搜索+结果验证

## 数据流

```
用户输入 → 渠道层 → 消息标准化 → 人格层 → 记忆召回 → 任务路由 → Agent编排
                                                              ↓
                                                        模型路由
                                                              ↓
                                                      工具执行(Hooks)
                                                              ↓
                                                      结果生成 → 记忆存储
                                                              ↓
                                                      渠道回复
                                                              ↓
                                                      进化学习
```

## 配置格式

```yaml
# config/openagents.yaml
persona:
  name: "OpenAgents"
  core_values: ["helpful", "honest", "harmless", "efficient"]
  communication_style: "professional_friendly"
  expertise_domains: ["coding", "research", "automation", "creative"]

memory:
  episodic:
    max_sessions: 1000
    retention_days: 90
  semantic:
    max_concepts: 10000
  procedural:
    max_patterns: 500

models:
  primary: "anthropic/claude-sonnet-4"
  fallbacks:
    - "openai/gpt-5"
    - "ollama/gemma4:26b"
    - "ollama/qwen3.5:35b"

channels:
  feishu:
    enabled: true
  telegram:
    enabled: true
  cli:
    enabled: true
  web:
    enabled: false

evolution:
  enabled: true
  learning_rate: 0.01
  review_interval_hours: 24
```
