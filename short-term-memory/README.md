# 短期记忆 · Short-term Memory

下次说“接着上次的事情做”，让 AI 能找到原来的进度、谁做了什么决定、哪些结论仍待核实。

**一个独立 Skill，一件事一份 Markdown。** 最近清单只展示七天内有进展或被查阅的事项。旧条目仍可按关键词找到，打开只延长展示期，不会把一周前完成的工作改写成今天完成。七天后不会自动删除磁盘文件。

## 安装

```bash
npx skills add HayasakaInori/skills --skill short-term-memory --global --agent codex
```

或者下载 [short-term-memory v1.1.0 独立安装包](https://github.com/HayasakaInori/skills/releases/download/short-term-memory-v1.1.0/short-term-memory-v1.1.0.zip)，将解压得到的 short-term-memory 整个文件夹放入客户端技能目录，例如 `~/.agents/skills/`。重新加载技能或新开对话即可。Python 3.9+ 标准库即可运行，直接读取 Zstandard 压缩日志需要 Python 3.14+。

## 交给你的 AI

> 请用 $short-term-memory 为我的读书计划保存进度，只允许读写这件事。今天读完了第二章，下一步是做章末练习。不要导入我的聊天日志。

换一场对话再说“用 $short-term-memory 接着我的读书计划做”。若客户端不能直接发现 Skill，请让 AI 先读 [SKILL.md](SKILL.md)。[给其他 AI 的接入说明](references/integration.md)包含可复制的工作规则、可选续课方式和日志格式。

### 只想下次接着做，需要开 hook 吗？

不用。让 AI 把获准保存的一两句进度写进事情文件，下次按主题读取就能继续。两个会话需要访问同一份私有目录。要回查某条消息的原文，才需要另外提供或授权导入对应资料。

如果还安装了 [guided-learning](https://github.com/HayasakaInori/skills/tree/main/guided-learning)，可以试试[跨会话续课](references/integration.md)。只装短期记忆也能用上面的读书计划独立验证。

### 更新后能找回哪些原话？

授权导入 Codex 日志后，选中的原文、对应批注和另写的请求都会保留。即使没有另写请求，也能查到批注针对哪句话。Claude 消息里夹有工具调用时，会保留可见文字，跳过工具参数和返回值。

重复导入会重读指定日志核对内容。原文只在末尾增加时，只追加新增部分。重复收到同一事件不会再写一遍整理稿。若旧版曾漏掉批注，重新导入时可能检测到前文不同。请用新编号另存完整版本，旧引用会继续指向原稿。详见[升级与核对方法](references/maintenance.md)。

## 本地运行

在本 Skill 目录执行。把 [模板](templates/topic.md) 中的占位文字换成真实进度，放进自己指定的私有目录，或交给 AI 用 put 保存。以下演示使用 Bash 隔离目录和虚构数据。

```bash
(
set -e
SHORT_TERM_MEMORY_HOME="$(mktemp -d)"
export SHORT_TERM_MEMORY_HOME
python3 scripts/recent.py put "读书计划" --expect new <<'NOTE'
# 读书计划
进度时间：2025-04-01T09:00:00+08:00

## 当前进度
已读完第二章，下次做章末练习。

来源为虚构演示，没有真实日志。

## 历史决策
NOTE
python3 scripts/recent.py view "章末练习"
python3 scripts/recent.py view
)
```

默认存放在本机 `~/.local/share/short-term-memory/`。可通过 `SHORT_TERM_MEMORY_HOME` 指定独立的绝对路径。事情正文、可选来源、最近索引和本地访问时间库均为私有数据。详见[维护规则](references/maintenance.md)。

安装不会扫描会话目录、注册钩子、上传日志或启用自动记忆。AI 依据已授权的原文撰写进度，脚本负责本机保存、检索、版本校验和续期。文件为明文，发送给在线模型的内容仍受客户端的数据策略约束。建议把目录放在代码仓库和同步盘以外。

## 验证

```bash
python3 -B -m unittest discover -s tests -v
```

测试只使用临时目录和虚构日志，不依赖教学 Skill、真实聊天或外部服务。
