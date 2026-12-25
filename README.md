# HayasakaInori Skills

个人 OpenAI Codex Skills 集合。仓库中的每个一级目录代表一个可以单独发现和安装的 Skill。

本仓库中的 Skill 主要由 Codex 协助编写。外部依赖、验证方式和权限边界记录在各 Skill 的说明与测试中；使用前请结合自己的环境审阅。

## Skills

| Skill | 用途 | 文档 |
|---|---|---|
| `creating-codex-themes` | 创建、修复并验收 Codex 桌面主题 | [使用说明](creating-codex-themes/README.md) |
| `guided-learning` | 先备课，听取自己的解释，用草稿和对照带着推。含直接解释与可选个人知识维护 | [使用说明](guided-learning/README.md) · [给其他 AI 的接入说明](guided-learning/references/integration.md) |
| `explain-chain-first` | 独立的直接解释包。用同一例子讲清公式、机制、证据与下一步 | [使用说明](explain-chain-first/README.md) · [公式与性质](explain-chain-first/references/relations.md) |
| `short-term-memory` | 按事情找回进度与决策，七天滚动展示，按原消息定位证据 | [使用说明](short-term-memory/README.md) · [给其他 AI 的接入说明](short-term-memory/references/integration.md) |

## 查看与安装

查看仓库中所有可用 Skill：

```bash
npx skills add HayasakaInori/skills --list
```

安装其中一个 Skill：

```bash
npx skills add HayasakaInori/skills \
  --skill <skill-name> \
  --global \
  --agent codex \
  --yes
```

例如安装 `creating-codex-themes`：

```bash
npx skills add HayasakaInori/skills \
  --skill creating-codex-themes \
  --global \
  --agent codex \
  --yes
```

## 仓库约定

```text
skills/
├── README.md
├── creating-codex-themes/
│   ├── SKILL.md
│   ├── README.md
│   ├── agents/
│   ├── references/
│   ├── scripts/
│   └── tests/
└── another-skill/
    ├── SKILL.md
    └── README.md
```

每个 Skill 必须有自己的 `SKILL.md`。`README.md`、`agents/`、`references/`、`scripts/` 和 `tests/` 按该 Skill 的实际需要添加，不在仓库根目录混放多个 Skill 的专属资料，也不发布内部实施记录或会话证据。
