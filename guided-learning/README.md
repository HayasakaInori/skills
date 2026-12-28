# 引导式学习 · Guided Learning

让 AI 在你作答前核实依据。你可以先说一个没把握的解释，老师会挑一个能检验它的例子，把中间运算写出来，留出你想自己推的那一步。已经有了预测就接着验证，想直接听答案也可以。

**这是一个 Skill。** 安装一次就有引导教学、直接解释和个人知识维护三个模块。脚本使用 Python 3.9 及以上版本的标准库，无第三方依赖。

## 安装

在支持 Skills CLI 的环境中，从仓库里单独选择这一项。

```bash
npx skills add HayasakaInori/skills --skill guided-learning --global --agent codex
```

也可以下载 [guided-learning v1.2.0 独立安装包](https://github.com/HayasakaInori/skills/releases/download/guided-learning-v1.2.0/guided-learning-v1.2.0.zip)。解压后把整个 `guided-learning` 文件夹放到客户端的技能目录，例如 `~/.agents/skills/`。确保目录下直接可见 `SKILL.md`。重新加载技能或开启新会话。两种方式任选其一。

**交给其他 AI 的一句话**

> 请先读 guided-learning/SKILL.md，按我当前的请求选择教学、解释或个人知识维护。要记住我学会了什么之前，请读 references/knowledge.md 并确认我同意记录。不要把示例数据当成我的经历。

[接入其他 AI、权限和跨会话续课](references/integration.md) · [个人知识的读写规则](references/knowledge.md)

## 试一次

| 你对 AI 说 | 应该看到什么 |
|---|---|
| 用 $guided-learning 带我理解中位数，我会算平均数。 | 先明确要比较什么，再给一个能看出差别的例子。可保存备课稿时提供编号 |
| 甲组 1 人平均 10 分，乙组 3 人平均 2 分。为什么按人算不能报 6 分？ | 对齐公式、中文算式和数字，让你看出每个乘数和分母从哪来 |
| 模拟一次产品面试，先不要告诉我解法。 | 事前准备评价依据，区分想法与有证据的经历 |
| 只允许记录这次我独立答出的数学结论，提醒我哪些还没验证。 | 只保存有依据的部分，标明提示、范围与未验证点 |

## 换一个会话继续

没有进度工具时，结束前让 AI 留一行交接，下次直接贴给它。可写成“按人算平均分，已经弄清分母是总人数。下次从两组人数相同时会怎样开始”。有备课编号或后续纠正时一起带上。

想在本机按主题找回这行进度，可以另装 [short-term-memory](https://github.com/HayasakaInori/skills/tree/main/short-term-memory)，参考[两次对话的用法](references/integration.md)。只授权这件事即可，无需导入聊天、配置 hook 或开启个人知识记录。

## 直觉怎么检验

比如“给距离取更高的次方，远处那个人移动时，中心就会跟得更多”。先分清你说的是他原来有多大的拉力、再动一步拉力增加多少，还是中心最后跟了多少。老师会分别改幂次、距离和人数，让你看见符合预测的情形以及边界。

[一份算完的数学草稿](references/relations.md) · [老师怎样挑例子和接着讲](references/teaching.md) · [怎样把计算放回完整过程](references/board.md)

只需要直接解释时也可以单独安装 [explain-chain-first](https://github.com/HayasakaInori/skills/tree/main/explain-chain-first)。已装教学包无需另装。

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
