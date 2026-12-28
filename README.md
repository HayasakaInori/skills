# HayasakaInori Skills

让 Codex 在你问问题时直接讲清楚，想自己推时留一步，换一个会话后还能从上次停下的地方继续。

## 把这句话发给你的 AI

```text
请按 https://github.com/HayasakaInori/skills 中的 setup/README.md 为我配置 Codex。
启用日常解释和引导教学，接入个人知识维护与跨会话接续。保留我的已有配置。
要保存个人数据，先说清记什么、放在哪里、谁能看到，征得我同意后再启用。
装完请实际验证，告诉我哪些已生效。
```

让能操作你电脑的 AI 按[安装指南](setup/README.md)在本机执行。只想先试试讲解，可以直接说“先不记任何内容”。你仍然可以随时切换讲解和练习。

## 体验有什么不同

| 你可以这样说 | Codex 应该怎样做 |
|---|---|
| “甲组 1 人平均 10 分，乙组 3 人平均 2 分，合起来为什么不是 6 分？” | 先回答 4 分，再用同一组数字讲清人数怎样影响总分和人均分。关键计算把公式、中文和数字逐项对齐。 |
| “我想自己推，先别说答案。” | 给出必要前提和草稿，留下一步。听完你的思路，再找一个能检验它的例子。 |
| “以后从我已经会的地方讲。” | 经同意，按你实际展示的理解选择起点，保留还没验证的部分。 |
| “继续上次的分组平均数。” | 经同意，按主题找回上次算到哪一步和下一个问题。找不到记录时直说。 |

如果你只问“这个方案能不能用”，也应先得到结论、影响判断的关键条件，以及哪些已核实、哪些还有疑问。这里的规则不依赖某个推理档位，实际表现仍会受模型、客户端和项目指令影响。

## 自己安装

本机需要 Git 和 Python 3.9 以上版本。在一个新目录中运行下列命令，先看预览和[日常规则](setup/daily.md)。

```bash
git clone --depth 1 https://github.com/HayasakaInori/skills.git
cd skills
python3 setup/install.py plan
```

确认路径和规则合适后，在同一仓库内运行。安装会自动用临时数据验证，之后也可以单独复查。

```bash
python3 setup/install.py install
python3 setup/install.py check
```

新开对话试试上面的例子。安装器只放入两个 Skill 和一段全局指令。它不会替你授权记录、读取旧聊天或安装 Hook。要启用个性化和续接、处理已有配置或撤回规则，请看[安装与验收指南](setup/README.md)。

## 也可以单独使用

| 入口 | 适合谁 |
|---|---|
| [guided-learning](guided-learning/README.md) | 想在直接解释和引导教学之间切换，也可单独授权维护个人知识。 |
| [short-term-memory](short-term-memory/README.md) | 只想保留工作进度、决定和来源。最近列表展示七天，旧记录仍可搜索。 |
| [explain-chain-first](explain-chain-first/README.md) | 只想把日常解释讲清楚。完整安装已包含相同的解释规则，无需重复安装。 |

用 `npx skills add HayasakaInori/skills --list` 查看可选包。单独安装时按各包说明配置，日常规则不会自动加入。

本仓库由 Codex 协助编写。可以查看[安装脚本](setup/install.py)、[验证用例](setup/tests/test_install.py)和[历史归档](archive/README.md)。
