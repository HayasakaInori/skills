# 可选的 Codex 会话回调

[普通安装](README.md)已经能按主题接续。只有本人另外希望自动保留可查的原文或在恢复旧会话时延长展示时间，才需要这里的操作。

| 事件 | 会发生什么 | 需要的单独许可 |
|---|---|---|
| `Stop` | 一轮结束时，从事件指向的日志提取可见对话，写入短期记忆的 `来源/`。可能保留私密原话和批注。 | 指定可以自动读取的日志目录，允许持续保存该范围内的会话副本。 |
| `SessionStart` 的 `resume` | 恢复会话时，依据已有的会话引用，延长最近关联的一件事的展示时间。 | 允许更新访问记录。无须读取聊天日志。 |

两个回调都不会替你总结进度或认定某句话是决定。**日志目录可能同时包含其他项目。** 只允许一个主题或一份日志时，不要对整个目录启用自动导入。可按[接入说明](../short-term-memory/references/integration.md)只导入指定文件。记录是本地明文，停用不会自动清除已保存的副本。

## 给负责安装的 AI

先按 [Codex 官方 Hook 文档](https://developers.openai.com/codex/hooks/)核实客户端支持的事件、字段、配置来源和信任状态。以下为 macOS 或 Linux 用户级 `$CODEX_HOME/hooks.json` 的结构示例，默认位置为 `~/.codex/hooks.json`。

1. 只取本人批准的事件。核对 Python 解释器、已安装的 `recent.py`、数据目录，以及 Stop 获准的日志目录。所有占位路径都替换成已核实的绝对路径，按当前 shell 的参数规则引用，再做 JSON 编码。自定义 `SHORT_TERM_MEMORY_HOME` 时确保回调和日常查阅使用同一个私有目录。
2. 先查是否已经通过其他配置接入相同事件。保留原文件副本和其他回调，合并到对应数组，去重。不要把聊天内容拼成命令。客户端需要本人审阅信任时，说明两条命令的作用，由本人在 `/hooks` 中审核。待审核时只报告已配置。
3. 经授权用一场无敏感信息的测试对话验证。对照原话检查最后一条答复、追加后的旧引用、重复事件没有重复消息。验证恢复时，先按[来源定位说明](../short-term-memory/references/maintenance.md)在测试事情中引用这个会话，再恢复它，核对访问时间和进度正文。测试后的示例只在明确的测试范围内清理。

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "resume",
        "hooks": [
          {
            "type": "command",
            "command": "'/path/to/python3' '/path/to/short-term-memory/scripts/recent.py' resume-hook"
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "'/path/to/python3' '/path/to/short-term-memory/scripts/recent.py' stop-hook codex --root '/path/to/approved/logs'"
          }
        ]
      }
    ]
  }
}
```

未收到事件、日志超出范围、会话编号不符或最后一条答复尚未写入时，查明原因再重试。不要为了通过测试放宽目录或信任限制。撤回许可时，移除这次加上的相应回调并核对客户端不再触发，保留其他配置。
