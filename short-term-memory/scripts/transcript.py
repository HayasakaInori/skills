"""Dialogue extraction shared by the standalone importer and the local archive.

No filesystem discovery, imports of private clients, hooks or persistence here.
A record contains the original visible text. A portable copy can omit client
identifiers while retaining each selection, comment and separate request.
"""
import json
import re
from typing import NamedTuple


class Message(NamedTuple):
    role: str
    text: str
    phase: str = ""


def answer_text(value):
    """Some wire copies append client citations after the visible answer."""
    return value.partition("<oai-mem-citation>")[0].strip()


def final_matches(role, phase, text, expected):
    return (role == "assistant" and phase in ("", "final_answer")
            and answer_text(text) == answer_text(expected))


def text_blocks(content, *, claude=False):
    """Tool results can sit beside user text. Never descend into tool blocks."""
    if isinstance(content, str):
        return content.strip()
    if not isinstance(content, list):
        return ""
    kinds = ("text",) if claude else ("text", "input_text", "output_text")
    pieces = []
    for part in content:
        if not isinstance(part, dict):
            continue
        kind = part.get("type", "text" if not claude else "")
        text = part.get("text")
        if (isinstance(kind, str) and kind.lower() in kinds
                and isinstance(text, str) and text.strip()):
            pieces.append(text.strip())
    return ("\n\n" if claude else "\n").join(pieces)


def codex_message(event_type, payload):
    """Recognize the client-visible event and its transport copy, not reasoning."""
    if not isinstance(payload, dict):
        return None
    kind = payload.get("type")
    if event_type == "response_item" and kind == "message":
        role = payload.get("role")
        text = text_blocks(payload.get("content"))
    elif event_type == "event_msg" and kind in ("user_message", "agent_message"):
        role = "user" if kind == "user_message" else "assistant"
        text = payload.get("message")
    elif event_type == "event_msg" and kind == "item_completed":
        payload = payload.get("item")
        if not isinstance(payload, dict):
            return None
        role = {"UserMessage": "user", "AgentMessage": "assistant"}.get(payload.get("type"))
        text = text_blocks(payload.get("content"))
    else:
        return None
    if role in ("user", "assistant") and isinstance(text, str) and text.strip():
        return Message(role, text.strip(), payload.get("phase") or "")
    return None


def claude_text(content):
    return text_blocks(content, claude=True)


def antigravity_message(kind, source, content):
    if not isinstance(content, str):
        return None
    if (kind, source) == ("USER_INPUT", "USER_EXPLICIT"):
        excerpts = re.findall(r"<USER_REQUEST>(.*?)</USER_REQUEST>", content, re.S)
        text = ("\n\n".join(s.strip() for s in excerpts) if excerpts
                else content.partition("<ADDITIONAL_METADATA>")[0]).strip()
        if text and not text.startswith("<CONVERSATION_HISTORY>"):
            return Message("user", text)
    elif (kind, source) == ("PLANNER_RESPONSE", "MODEL") and content.strip():
        return Message("assistant", content.strip())
    return None


def dialogue(kind, obj):
    """Extract a readable dialogue message independently of the archive path."""
    if not isinstance(obj, dict) or obj.get("isSidechain") or obj.get("isMeta"):
        return None
    if kind == "codex":
        return codex_message(obj.get("type"), obj.get("payload"))
    if kind == "antigravity":
        return antigravity_message(obj.get("type"), obj.get("source"), obj.get("content"))
    if kind == "claude":
        role, message = obj.get("type"), obj.get("message")
        if not isinstance(message, dict):
            return None
        text = claude_text(message.get("content"))
    elif kind == "plain":
        role, text = obj.get("role"), obj.get("text")
    else:
        return None
    if role in ("user", "assistant") and isinstance(text, str) and text.strip():
        return Message(role, text.strip())
    return None


def portable_text(message):
    """Do not use a search excerpt as evidence. Keep each quote with its comment."""
    value = message.text
    if message.role != "user":
        return value
    if value.startswith("# Files mentioned") and "<response-annotations>" not in value:
        return value.partition("## My request:")[2].strip()
    if not value.startswith(("# Response annotations:", "# Files mentioned")):
        return value
    _, start, data = value.partition("<response-annotations>")
    if not start:
        raise ValueError("批注没有完整的起止标记")
    # The selected text may itself quote the XML delimiter or request heading.
    data = data.lstrip()
    entries, offset = json.JSONDecoder().raw_decode(data)
    trailing = data[offset:].lstrip()
    if not trailing.startswith("</response-annotations>"):
        raise ValueError("批注没有完整的起止标记")
    remainder = trailing[len("</response-annotations>"):]
    if not isinstance(entries, list):
        raise ValueError("批注格式不完整")
    sections = []
    for item in entries:
        if not isinstance(item, dict):
            raise ValueError("批注条目无效")
        for field, label in (("text", "选文"), ("annotation", "批注")):
            part = item.get(field)
            if part is not None and not isinstance(part, str):
                raise ValueError("批注内容无效")
            if part:
                sections.append(label + "｜" + part)
    request = remainder.partition("## My request:")[2].strip()
    if request:
        sections.append(request)
    return "\n".join(sections)
