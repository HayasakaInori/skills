# HayasakaInori Skills

个人 OpenAI Codex Skills 集合。仓库中的每个一级目录代表一个可以单独发现和安装的 Skill。
都是codex写的我一个字都没看过也不知道有没有带别人写的依赖skill上来quq。

## Skills

| Skill | 用途 | 文档 |
|---|---|---|
| `creating-codex-themes` | 创建、修复并验收 Codex 桌面主题 | [使用说明](creating-codex-themes/README.md) |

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
│   ├── tests/
│   ├── docs/
│   └── evidence/
└── another-skill/
    ├── SKILL.md
    └── README.md
```

每个 Skill 必须有自己的 `SKILL.md`。`README.md`、`agents/`、`references/`、`scripts/`、`tests/`、`docs/` 和 `evidence/` 按该 Skill 的实际需要添加，不在仓库根目录混放多个 Skill 的专属资料。
