"""One local UTF-8 JSON file per concept, with revision checks and withdrawal."""
import argparse
from datetime import datetime, timezone
import json
import os
import re
import sys

from storage import folder, write_snapshot

FIELDS = {"label", "evidence", "kind", "source", "assistance", "judgment", "limits", "reason"}
KINDS = {"quote", "observation", "self_report"}
REVISION_FIELDS = {"revision", "recorded_at", "active"}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(record):
    if not isinstance(record, dict) or set(record) not in (FIELDS, FIELDS | {"technical_review"}):
        raise ValueError("请按模板填写字段，不附加完整会话")
    if not all(text(record[k]) for k in FIELDS) or record["kind"] not in KINDS:
        raise ValueError("字段须为非空文本，kind 仅支持 quote、observation、self_report")
    if "technical_review" in record and not text(record["technical_review"]):
        raise ValueError("技术核验须为文字，未核验时省略该项")


def load(path):
    if path.is_symlink():
        raise ValueError("跳过符号链接")
    if not path.exists():
        return []
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("topic") != path.stem or doc.get("format") != 1:
        raise ValueError("主题或格式不匹配")
    rows = doc.get("revisions")
    if not isinstance(rows, list) or not rows:
        raise ValueError("历史为空")
    for number, row in enumerate(rows, 1):
        if (not isinstance(row, dict) or row.get("revision") != number
                or not isinstance(row.get("active"), bool) or not text(row.get("recorded_at"))):
            raise ValueError("修订历史异常")
        body = {k: v for k, v in row.items() if k not in REVISION_FIELDS}
        if row["active"]:
            validate(body)
        elif set(body) != {"reason"} or not text(body["reason"]):
            raise ValueError("停用原因缺失")
    return rows


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def update(path, args):
    body = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    active = args.command == "record"
    if active:
        validate(body)
        body.setdefault("technical_review", "未核验")
    elif not isinstance(body, dict) or set(body) != {"reason"} or not text(body["reason"]):
        raise ValueError("停用时仅提交非空的 reason")
    lock = path.with_suffix(".lock")
    try:
        lock.mkdir(mode=0o700)
    except FileExistsError:
        raise ValueError("主题正在更新，请稍后重读。不要移除其他进程的锁")
    try:
        rows = load(path)
        if len(rows) != args.expect:
            raise ValueError("版本已经变化，请重读后合并")
        if not active and (not rows or not rows[-1]["active"]):
            raise ValueError("没有可停用的当前记录")
        if active and rows and not rows[-1]["active"] and not args.reactivate:
            raise ValueError("记录已停用。取得恢复授权后才能传 --reactivate")
        row = dict(body, revision=len(rows) + 1, active=active,
                   recorded_at=datetime.now(timezone.utc).isoformat())
        doc = {"format": 1, "topic": path.stem, "revisions": rows + [row]}
        write_snapshot(path, (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode())
        if load(path) != doc["revisions"]:
            raise ValueError("写后核对失败，请检查本机文件")
        emit({"topic": path.stem, "revision": row["revision"], "active": active})
    finally:
        lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    sub.add_parser("list")
    for operation in ("show", "history", "record", "withdraw"):
        cmd = sub.add_parser(operation)
        cmd.add_argument("topic")
        if operation in ("record", "withdraw"):
            cmd.add_argument("--expect", required=True, type=int)
        if operation == "record":
            cmd.add_argument("--reactivate", action="store_true")
    args = parser.parse_args()
    if hasattr(args, "topic") and not re.fullmatch("[a-z0-9][a-z0-9-]{0,63}", args.topic):
        parser.error("主题编号需为 1 至 64 位小写英文、数字和连字符，以字母或数字开头")
    root = folder("knowledge", create=args.command in {"init", "record"})
    if args.command == "init":
        print(root)
    elif args.command == "list":
        index = []
        for path in sorted(root.glob("*.json")):
            last = load(path)[-1]
            if last["active"]:
                index.append({"topic": path.stem, "label": last["label"], "revision": last["revision"]})
        emit(index)
    else:
        path = root / (args.topic + ".json")
        if args.command in {"record", "withdraw"}:
            update(path, args)
            return
        rows = load(path)
        if not rows:
            raise ValueError("没有该主题")
        if args.command == "history":
            emit(rows)
        elif not rows[-1]["active"]:
            emit({"active": False, "revision": len(rows)})
        else:
            emit(rows[-1])


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
