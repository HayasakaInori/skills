"""Opt-in import of visible messages. Keep physical source lines stable."""
import json
from pathlib import Path
import re

from archive_io import save_bytes
from topics import timestamp
from transcript import answer_text, dialogue, final_matches, portable_text

SID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.@-]{0,127}")
HEADER = re.compile(r"^## L(\d+) · (user|assistant) · (\S+)$")
SKIP = ("<environment_context>", "<permissions instructions>", "<subagent_notification>",
        "<turn_aborted>", "# AGENTS.md instructions", "<local-command-", "<command-name>",
        "<system-reminder>", "This session is being continued from a previous conversation",
        "<task-notification>", "<user_query_canceled>", "<ADDITIONAL_METADATA>", "<CONVERSATION_HISTORY>")


class PendingFinal(ValueError):
    """The client fired Stop before its final record reached the source."""


def visible(kind, obj, msg):
    if not msg:
        return None
    if kind == "codex" and msg.role == "assistant" and msg.phase not in ("", "final_answer"):
        return None
    if kind == "antigravity" and obj.get("tool_calls"):
        return None
    stamp = obj.get("created_at" if kind == "antigravity" else "timestamp")
    if not isinstance(stamp, str) or msg.text.startswith(SKIP):
        return None
    value = portable_text(msg)
    if not value:
        return None
    timestamp(stamp)
    return msg.role, stamp, value


def same_message(first, second):
    # Adjacent wire/UI copies can be in either order. Two user turns with
    # the same words are still independent, even when timestamps coincide.
    a, b = first[2], second[2]
    return (second[0] == first[0] + 1 and first[1] != second[1] and a[0] == b[0]
            and (a[2] == b[2] or (a[0] == "assistant" and answer_text(a[2]) == answer_text(b[2]))))


def location(data, sid):
    if not SID.fullmatch(sid):
        raise ValueError("会话编号只允许字母、数字和 . _ @ - ，以字母或数字开头")
    path = data / "来源" / (sid + ".md")
    if path.is_symlink():
        raise ValueError("不能使用符号链接作为来源")
    return path


def import_log(data, kind, sid, source, quiet=False, *, hook=None):
    path = location(data, sid)
    source = Path(source).expanduser()
    if source.is_symlink() or not source.is_file() or source.suffix not in (".jsonl", ".zst"):
        raise ValueError("请指定获准读取的普通 JSONL 或 .zst 文件")
    anchors = set()
    if kind == "codex" and path.is_file():
        # A previous Stop may have saved the first copy before the second
        # arrived. A binary scan also works after a torn UTF-8 suffix.
        with path.open("rb") as old:
            anchors = {int(match[1]) for line in old if (match := re.match(rb"## L(\d+) ", line))}
    if source.suffix == ".zst":
        try:
            from compression import zstd
        except ImportError:
            raise ValueError("压缩文件需 Python 3.14+，也可先在本机解压")
        stream = zstd.open(source, "rb")
    else:
        stream = source.open("rb")
    lines = [f"# {sid} · {kind}", ""]
    bad = 0
    events = []
    paired = False
    partial = False
    expected = hook.get("last_assistant_message") if hook else None
    if expected is not None and not isinstance(expected, str):
        raise ValueError("停止事件的最后答复须为文本")
    matched = False
    identity = None
    with stream:
        for n, raw in enumerate(stream, 1):
            if not raw.endswith(b"\n"):
                partial = True
                break
            if not raw.strip():
                continue
            try:
                obj = json.loads(raw.lstrip(b"\x00") if kind == "claude" else raw)
                msg = dialogue(kind, obj)
                if hook and isinstance(obj, dict):
                    if kind == "codex" and obj.get("type") == "session_meta":
                        meta = obj.get("payload")
                        if isinstance(meta, dict):
                            identity = meta.get("id") or meta.get("session_id") or identity
                    if kind == "claude" and not obj.get("isSidechain"):
                        identity = obj.get("sessionId") or identity
                if msg and expected:
                    matched = False
                event = visible(kind, obj, msg)
            except (TypeError, ValueError, OverflowError):
                bad += 1
                continue
            if event:
                if expected:
                    matched = final_matches(msg.role, msg.phase, msg.text, expected)
                row = n, obj.get("type"), event
                if kind == "codex" and events and not paired and same_message(events[-1], row):
                    # Preserve previously published line numbers. For a new
                    # pair prefer the response_item used by earlier releases.
                    if row[1] == "response_item" and events[-1][0] not in anchors:
                        events[-1] = row
                    paired = True
                    continue
                paired = False
                events.append(row)
    if identity and identity != sid:
        raise ValueError("停止事件与日志中的会话编号不一致")
    if expected and not matched:
        raise PendingFinal("日志中还没有本轮最终答复，请在记录完整后重试")
    total = len(events)
    for number, _, (role, stamp, body) in events:
        lines.append(f"## L{number} · {role} · {stamp}")
        lines.extend("> " + s for s in body.splitlines())
        lines.append("")
    if not total:
        raise ValueError("没有可用的完整对话行，请检查格式、时间和末尾换行")
    result = "\n".join(lines) + "\n"
    # The caller serializes imports with BEGIN IMMEDIATE. A rewritten
    # source must never move the user's existing file-and-line citations.
    save_bytes(path, result.encode("utf-8"))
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
