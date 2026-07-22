# Creating Codex Themes

一个只面向 OpenAI Codex 桌面应用的主题制作 Skill。它把输入研究、页面规划、CSS 与图片素材、CodeDrobe 打包、应用和真实模式验收串成一条可重复流程。

返回 [Skill 集合首页](../README.md)。

## Skill 路径

- GitHub 仓库中的 Skill 入口：`creating-codex-themes/SKILL.md`；
- 全局安装后的入口：`~/.codex/skills/creating-codex-themes/SKILL.md`；
- 调用名：`$creating-codex-themes`。

本目录是 `creating-codex-themes` 的独立发布单元。`SKILL.md`、`agents/`、`references/` 和 `scripts/` 是运行时核心，`tests/` 保存公开验证；内部实施记录和会话证据不进入发布树。

## 支持的输入

图片与专业术语是同级入口，不存在“没有图片才退化到术语”的关系。

| 输入 | 处理方式 |
|---|---|
| 真人图片 | 不从图片识别人。由用户提供身份、背景、用途和授权语境，再形成视觉 brief。 |
| 动漫、漫画或游戏图片 | 搜索并确认作品、角色、剧情背景、关系和反复出现的意象，确认后再制作。 |
| 专业术语或具名视觉体系 | 不要求图片。研究术语的既定含义、领域、历史或虚构语境和视觉惯例；`Amadeus` 也走此入口，先确认具体所指。 |

首轮提示已经给出的模式、制作方式、含义、配色、意象、排除项、页面用途和 icon 来源会被直接记录，不会重复询问；未给出或仍需外部确认的内容继续研究和补问。

## 基于哪些 Skill

- `$creating-codex-themes`：主流程，负责输入门槛、研究、页面规划、icon 来源和验收边界。
- `$codedrobe-theme`：稳重路线执行 Skill，负责 DOM 快照、Codex CSS 约束、打包、probe、apply、verify 和 restore。
- Dream Skin：花里胡哨、图片主导的可选运行时；负责连续壁纸、图片安全区、主题切换和独立 verify/restore。它不是 `$codedrobe-theme` 的替代品，不能与 CodeDrobe 注入器并行运行。
- `$imagegen`：按需使用，只在用户批准图片生成或 Search-first icon 流程需要 missing-only Img2Img 时启用。
- Web 搜索：动漫、游戏、专业术语研究和可用素材搜索时使用。

CodeDrobe Skills 与 QQ2007 主题仓库只作为结构和制作方法参考，不表示可以直接复用其中的品牌图片或其他受限制素材。

## 运行时路线

- 视觉目标强调花哨、整窗图片氛围、静态装饰和快速换图：选择 Dream Skin；读取 `references/dream-skin-route.md`，并使用官方仓库的 macOS `SKILL.md` 与脚本。
- 视觉目标强调稳重、原生结构、语义选择器、`.codedrobe-theme` 交付和版本兼容：选择 `$codedrobe-theme`。
- 不确定时先问路线，不同时启动两个注入器。

## 环境要求

- OpenAI Codex desktop app；
- macOS（当前已验证环境）；
- Git；
- Node.js 与 npm/npx；
- CodeDrobe Core：全局 `codedrobe`，或固定版本 `npx --yes @codedrobe/core@0.6.1`；
- 首次安装、研究和素材搜索所需的网络连接；
- 主题应用和验收时可访问 Codex 的本机 CDP 端口，默认通常为 `9335`。

普通重启不会自动打开 CDP。若 Codex 已经运行但没有调试端口，必须得到用户授权后再由 CodeDrobe 重启。沙箱访问 `127.0.0.1` 失败也不等于宿主端口不存在，需要从可访问宿主回环的上下文再次 probe。

## 安装

```bash
npx skills add HayasakaInori/skills --skill creating-codex-themes --global --agent codex --yes
```

初始化脚本会在缺少 `$codedrobe-theme` 时，从下表记录的 CodeDrobe Skills 固定提交创建临时只读检出，再从该本地检出安装；不会直接追踪上游最新分支。

## 外部依赖边界

| 依赖 | 固定版本或提交 | 使用方式 | 授权状态 |
|---|---|---|---|
| `@codedrobe/core` | `0.6.1` | npm 运行时后备 | Apache-2.0 |
| `CodeDrobe/skills` | `b3f3a9561ee068a4dcee64a6cbf5fece2252fcf4` | 安装 `codedrobe-theme` 并作为只读结构参考 | 上游仓库当前未声明 LICENSE，不随本仓库分发 |
| `Backtthefuture/qq2007theme` | `bda2ce35528bbad428ac2c660d85c7beabf41c00` | 只读结构参考 | 上游仓库当前未声明 LICENSE，不随本仓库分发 |
| `Fei-Away/Codex-Dream-Skin` | `e776fa6d5361a2bdd5c1614674397681e7b00874` | Dream Skin 图片主导路线的只读来源和 macOS 安装器 | MIT（上游 `macos/LICENSE`） |

本仓库没有打包上述 GitHub 仓库的源码、图片或品牌素材。不要把生成工程中 `references/` 下的内容作为本主题资产重新发布。

## 使用方式

在 Codex 中明确调用 `$creating-codex-themes`，并提供三类输入之一。

真人图片：

```text
使用 $creating-codex-themes，把我提供的真人图片做成 Codex 浅色主题。人物是……，背景是……，用途是个人本机主题，我拥有使用这张图片的许可。
```

动漫图片：

```text
使用 $creating-codex-themes，根据这张动漫图片研究作品、角色背景和代表意象，再制作 Codex 深夜主题。
```

专业术语：

```text
使用 $creating-codex-themes，以 Amadeus 和 memory preservation AI system 为一级输入研究并制作 Codex 深夜主题；不要假设我提供了参考图片。
```

也可以在第一条提示中一次写全，减少后续提问：

```text
使用 $creating-codex-themes。输入是专业术语 Amadeus，含义是保存人格记忆的 AI 系统；做深夜模式，采用 CSS 与图片混合方案，石墨黑与琥珀信号色，排除实验室喜剧意象，icon 使用 Franchise motifs。研究并确认其余背景后再给视觉 brief。
```

## 初始化主题工程

Skill 会在收集主题模式和制作方式之前先准备环境。手动运行时使用绝对路径：

```bash
sh ~/.codex/skills/creating-codex-themes/scripts/init-theme-workspace.sh \
  /absolute/path/to/theme-project \
  theme-slug
```

它会建立 Codex-only starter、验证 Core runner，并把以下固定提交检出到工程的 `references/` 中作为只读参考：

- `https://github.com/CodeDrobe/skills.git` @ `b3f3a9561ee068a4dcee64a6cbf5fece2252fcf4`
- `https://github.com/Backtthefuture/qq2007theme.git` @ `bda2ce35528bbad428ac2c660d85c7beabf41c00`

选择 Dream Skin 路线时，另外从 `https://github.com/Fei-Away/Codex-Dream-Skin.git` 检出 `e776fa6d5361a2bdd5c1614674397681e7b00874`，再阅读其 `macos/SKILL.md` 和安装脚本；该路线需要在 Codex 关闭后运行安装器。

## 验收重点

- 深色主题必须在实际 `electron-dark` 渲染器中截图，浅色主题反之；
- 浅底浅字或深底深字首先检查主题模式与宿主实际模式是否错位；
- 每个修改页面都要有真实截图，且无缺失节点和横向溢出；
- 置顶、归档等悬停控件必须验证默认、hover 和 focus-visible 三种 live 状态；
- 安装包与源包哈希一致；
- 未经授权不重启 Codex，不发布主题。

当前 Skill 只制作 Codex 主题；其他应用需另行扩展。
