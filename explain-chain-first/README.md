# 从已有理解讲清原因

适合已经有一个想法，想直接知道它什么时候成立、会影响什么的人。也适合看不懂某个数字、代码行为或两次结果的差别时使用。它会把必要的中间计算列出来，不要求先答题。

## 安装和使用

```bash
npx skills add HayasakaInori/skills --skill explain-chain-first --global --agent codex
```

也可以下载 [explain-chain-first v1.1.0 独立安装包](https://github.com/HayasakaInori/skills/releases/download/explain-chain-first-v1.1.0/explain-chain-first-v1.1.0.zip)，把解压后的整个 `explain-chain-first` 目录放进客户端的技能目录。其他能读文件的 AI 从 [SKILL.md](SKILL.md) 开始。这个包只含说明，不依赖脚本、知识库或后台服务，无需保存聊天。

想让日常解释也默认用这个 Skill，可在个人 `AGENTS.md` 中加一句“向我解释时，请用 `$explain-chain-first`，结合当前对话和我已授权查阅的相关记录，判断哪些前提需要补充。”

> 用 $explain-chain-first 解释。甲组 1 人，乙组 3 人。两组的平均分分别是 10 和 2，为什么大家的平均分不能直接报 6？把中间步骤写出来。

你会看到按组和按人各自算的是什么。[三行算式](references/relations.md)把公式、中文含义和数字逐项对齐，方便找回每组人数在计算中起的作用。只问结果时可以直接给答案。

也可以用它核对工作场景。

> 请求超时后页面没有显示报名成功。我能直接再交一次吗？先说风险，再说明该查什么。

[怎样核对一种解释](references/explaining.md) · [公式里的哪些项控制哪些性质](references/relations.md) · [从正常行为查到实际差异](references/behavior.md)

如果希望自己先提出解释、让老师挑一个能检验它的问题再反馈，可以使用同仓库的 [guided-learning](https://github.com/HayasakaInori/skills/tree/main/guided-learning)。教学包已包含这里的解释方法，两个包都能独立使用。
