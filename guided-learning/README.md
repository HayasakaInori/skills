# 引导式学习 · Guided Learning

让 AI 在看到你的回答之前先准备好答案。你可以直接问原因，也可以让它陪你一步步推导。下次要不要记住、记住哪些内容，由你决定。

**这是一个 Skill。** 安装一次就有引导教学、直接解释和个人知识维护三个模块。脚本使用 Python 3.9 及以上版本的标准库，无第三方依赖。

## 安装

在支持 Skills CLI 的环境中，从仓库里单独选择这一项。

```bash
npx skills add HayasakaInori/skills --skill guided-learning --global --agent codex
```

也可以从 [GitHub Releases](https://github.com/HayasakaInori/skills/releases) 下载名为 `guided-learning-v1.0.0.zip` 的附件。解压后把整个 `guided-learning` 文件夹放到客户端的技能目录，例如 `~/.agents/skills/`。确保目录下直接可见 `SKILL.md`。重新加载技能或开启新会话。两种方式任选其一。

**交给其他 AI 的一句话**

> 请先读 guided-learning/SKILL.md，按我当前的请求选择教学、解释或个人知识维护。要记住我学会了什么之前，请读 references/knowledge.md 并确认我同意记录。不要把示例数据当成我的经历。

[接入其他 AI、权限和跨会话续课](references/integration.md) · [个人知识的读写规则](references/knowledge.md)

## 试一次

| 你对 AI 说 | 应该看到什么 |
|---|---|
| 用 $guided-learning 带我理解中位数，我会算平均数。 | 有本地备课条件时先给出备课编号、学习层级和一道题，等你回答 |
| 这次直接告诉我为什么平均数会被一个大数拉高。 | 直接用例子解释，不强迫答题 |
| 模拟一次产品面试，先不要告诉我解法。 | 事前准备评价依据，区分想法与有证据的经历 |
| 只允许记录这次我独立答出的数学结论，提醒我哪些还没验证。 | 只保存有依据的部分，标明提示、范围与未验证点 |

## 文件与隐私

- 备课稿保存在本机 `~/.local/share/guided-learning/lessons/`。对话里可先公布内容编号，课后通过同一编号核对。编号能帮助发现替换，不能保证参考答案正确。
- 个人知识默认空白。经授权后，AI 用 [模板](templates/observation.json) 和脚本维护 `knowledge/` 下的主题文件。按主题保留证据、当前判断和修订历史。没有后台监听，也不需要短期记忆项目。
- 环境变量 `GUIDED_LEARNING_HOME` 可指定独立的本地绝对路径。文件为明文，勿放在共享目录或仓库。不要把私密信息交给不受信任的模型。无需落盘时直接说“本次不保存”。权限由使用者与客户端控制，脚本不能代替授权判断。
- 如需迁移，在本机私下复制数据目录。公开分发只复制 Skill 文件夹。脚本命令均从 Skill 根目录执行，Windows 可用 `py -3` 替代 `python3`。

## 验证安装包

在解压后的 `guided-learning` 目录运行以下命令。测试使用隔离的临时目录和虚构数据，不访问你的学习记录。

```bash
python3 -B -m unittest discover -s tests -v
```
