"""Opt-in import of visible messages. Keep physical source lines stable."""
import json
from pathlib import Path
import re

from topics import atomic, timestamp

SID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.@-]{0,127}")
HEADER = re.compile(r"^## L(\d+) · (user|assistant) · (\S+)$")
SKIP = ("<environment_context>", "<permissions instructions>", "<subagent_notification>",
        "<turn_aborted>", "# AGENTS.md instructions", "<local-command-", "<command-name>",
        "<system-reminder>", "This session is being continued from a previous conversation",
        "<task-notification>", "<user_query_canceled>", "<ADDITIONAL_METADATA>", "<CONVERSATION_HISTORY>")


def visible(kind, obj):
    if not isinstance(obj, dict) or obj.get("isSidechain") or obj.get("isMeta"):
        return None
    stamp = obj.get("timestamp")
    if kind == "codex":
        p = obj.get("payload")
        if obj.get("type") != "response_item" or not isinstance(p, dict) or p.get("type") != "message":
            return None
        role, value = p.get("role"), p.get("content")
        if role == "assistant" and p.get("phase") not in (None, "final_answer"):
            return None
    elif kind == "claude":
        role, msg = obj.get("type"), obj.get("message")
        if not isinstance(msg, dict) or msg.get("stop_reason") == "tool_use":
            return None
        value = msg.get("content")
    elif kind == "antigravity":
        stamp = obj.get("created_at")
        role = {("USER_INPUT", "USER_EXPLICIT"): "user",
                ("PLANNER_RESPONSE", "MODEL"): "assistant"}.get((obj.get("type"), obj.get("source")))
        if obj.get("tool_calls"):
            return None
        value = obj.get("content")
        if role == "user" and isinstance(value, str):
            parts = re.findall(r"<USER_REQUEST>(.*?)</USER_REQUEST>", value, re.S)
            value = "\n".join(parts) if parts else value.split("<ADDITIONAL_METADATA>", 1)[0]
    else:
        role, value = obj.get("role"), obj.get("text")
    if role not in ("user", "assistant"):
        return None
    if isinstance(value, list):
        if any(isinstance(b, dict) and b.get("type") in ("tool_use", "tool_result") for b in value):
            return None
        value = "\n".join(b["text"] for b in value if isinstance(b, dict)
                          and b.get("type") in ("text", "input_text", "output_text")
                          and isinstance(b.get("text"), str))
    if not isinstance(value, str) or not isinstance(stamp, str):
        return None
    value = value.strip()
    if not value or value.startswith(SKIP):
        return None
    if value.startswith(("# Files mentioned", "# Response annotations:")):
        request = value.partition("## My request:")[2].strip()
        if not request and "<response-annotations>" in value:
            items = json.loads(value.partition("<response-annotations>")[2].partition("</response-annotations>")[0])
            request = "\n".join(i["annotation"] for i in items if isinstance(i, dict) and i.get("annotation"))
        value = request
    if not value:
        return None
    timestamp(stamp)
    return role, stamp, value


def location(data, sid):
    if not SID.fullmatch(sid):
        raise ValueError("会话编号只允许字母、数字和 . _ @ - ，以字母或数字开头")
    path = data / "来源" / (sid + ".md")
    if path.is_symlink():
        raise ValueError("不能使用符号链接作为来源")
    return path


def import_log(data, kind, sid, source, quiet=False):
    path = location(data, sid)
    source = Path(source).expanduser()
    if source.is_symlink() or not source.is_file() or source.suffix not in (".jsonl", ".zst"):
        raise ValueError("请指定获准读取的普通 JSONL 或 .zst 文件")
    if source.suffix == ".zst":
        try:
            from compression import zstd
        except ImportError:
            raise ValueError("压缩文件需 Python 3.14+，也可先在本机解压")
        stream = zstd.open(source, "rb")
    else:
        stream = source.open("rb")
    lines = [f"# {sid} · {kind}", ""]
    total = bad = 0
    partial = False
    with stream:
        for n, raw in enumerate(stream, 1):
            if not raw.endswith(b"\n"):
                partial = True
                break
            if not raw.strip():
                continue
            try:
                event = visible(kind, json.loads(raw))
            except (TypeError, ValueError, OverflowError):
                bad += 1
                continue
            if event:
                role, stamp, body = event
                lines.append(f"## L{n} · {role} · {stamp}")
                lines.extend("> " + s for s in body.splitlines())
                lines.append("")
                total += 1
    if not total:
        raise ValueError("没有可用的完整对话行，请检查格式、时间和末尾换行")
    result = "\n".join(lines) + "\n"
    if path.exists():
        old = path.read_text(encoding="utf-8")
        if not result.startswith(old):
            raise ValueError("原有内容发生变化，请另用会话编号，保留旧引用")
        if result != old:
            atomic(path, result)
    else:
        atomic(path, result)
    if not quiet:
        print(json.dumps(dict(session=sid, messages=total, malformed=bad, partial_tail=partial)))


def messages(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        header = HEADER.fullmatch(line)
        if not header:
            continue
        body = []
        j = i + 1
        while j < len(lines) and lines[j].startswith("> "):
            body.append(lines[j][2:])
            j += 1
        number, role, stamp = header.groups()
        yield int(number), role, stamp, i + 1, "\n".join(body)


def locate(data, sid, number):
    path = location(data, sid)
    for n, role, stamp, target, _ in messages(path):
        if number == n:
            return (f"[{stamp} · {role} · 整理稿 L{target}](<../来源/{path.name}:{target}>) "
                    f"<!-- 会话 {sid} 原始 L{n} -->")
    raise ValueError("该行没有导入的可见消息")


def search(data, terms):
    count = 0
    for path in sorted((data / "来源").glob("*.md")):
        if path.is_symlink() or not path.is_file():
            continue
        for n, role, stamp, _, text in messages(path):
            if any(t.casefold() in text.casefold() for t in terms):
                print(json.dumps(dict(session=path.stem, line=n, role=role, timestamp=stamp,
                                      excerpt=" ".join(text.split())[:180]), ensure_ascii=False))
                count += 1
    return count
