"""Keep local task notes, source references and a seven-day activity index."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
import time

import evidence
import topics


def directory():
    env = os.environ.get("SHORT_TERM_MEMORY_HOME")
    root = Path(env).expanduser() if env else Path.home() / ".local/share/short-term-memory"
    if not root.is_absolute():
        raise ValueError("SHORT_TERM_MEMORY_HOME 必须为绝对路径")
    root = root.resolve()
    if Path(__file__).resolve().parents[1] in (root, *root.parents):
        raise ValueError("请把数据放在 Skill 目录以外")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name in ("事情", "来源", "最近对话.md", "visits.sqlite3"):
        if (root / name).is_symlink():
            raise ValueError("数据目录下不接受符号链接")
    for name in ("事情", "来源"):
        (root / name).mkdir(mode=0o700, exist_ok=True)
    return root


def parser():
    app = argparse.ArgumentParser(description=__doc__)
    commands = app.add_subparsers(dest="command", required=True)
    commands.add_parser("sync", help="刷新索引，不续期")
    commands.add_parser("view", help="列出最近事情，带词时搜索归档并续期命中项").add_argument("terms", nargs="*")
    commands.add_parser("open", help="打开事情或会话关联的事情").add_argument("id")
    ac = commands.add_parser("access", help="仅对已展示的手工查阅结果续期")
    ac.add_argument("via", choices=["打开", "搜索"])
    ac.add_argument("ids", nargs="+")
    put = commands.add_parser("put", help="从标准输入保存 AI 或用户编写的完整 Markdown")
    put.add_argument("name")
    put.add_argument("--expect", required=True, help="新建用 new，修改用 open 返回的完整摘要")
    commands.add_parser("resume-hook", help="从标准输入读取恢复事件")
    hook = commands.add_parser("stop-hook", help="仅导入显式授权目录下本次事件指定的对话")
    hook.add_argument("kind", choices=["codex", "claude", "antigravity"])
    hook.add_argument("--root", required=True, help="用户授权的日志目录绝对路径")
    hook.add_argument("--ag-full", action="store_true", help="明确允许从同一 AG 会话的 logs 目录读取完整日志")
    imp = commands.add_parser("import-log", help="仅导入指定的本地文件")
    imp.add_argument("kind", choices=["codex", "claude", "antigravity", "plain"])
    imp.add_argument("session")
    imp.add_argument("file")
    loc = commands.add_parser("locate", help="将原始行映射到本地整理稿")
    loc.add_argument("session")
    loc.add_argument("line", type=int)
    commands.add_parser("search-log", help="检索已导入的来源，不改事情访问时间").add_argument("terms", nargs="+")
    return app


def put(data, entries, args, body):
    path = data / "事情" / topics.filename(args.name)
    before = next((t for t in entries if t.path.name == path.name), None)
    if args.expect != (before.revision if before else "new") or bool(before) != path.exists():
        raise ValueError("文件已变化，请重新打开并合并，不要用旧稿覆盖")
    if not body.endswith("\n"):
        body += "\n"
    item = topics.Topic.parse(path, body)
    if before and item.updated < before.updated:
        raise ValueError("进度不能倒退，较早材料请补在历史里")
    if before and before.progress != item.progress and item.updated == before.updated:
        raise ValueError("当前进度已变化，请填写对应的新消息时间")
    if before and "## 历史决策" in before.text:
        previous = before.text.split("## 历史决策", 1)[1].strip()
        if previous and not item.text.partition("## 历史决策")[2].strip().startswith(previous):
            raise ValueError("请保留历史决策，在末尾追加变更")
    for sid, line in topics.SOURCE.findall(body):
        evidence.locate(data, sid, int(line))
    topics.atomic(path, body)
    print(f"{path}\nsha256 {item.revision}")


def choose(entries, ident, mode):
    exact = [t for t in entries if ident in (t.path.stem, t.path.name, str(t.path))]
    if exact and mode != "resume-hook":
        return exact
    linked = [t for t in entries if ident in t.sources]
    if mode == "resume-hook":
        return sorted(linked, key=lambda t: (-t.sources[ident], t.path.name))[:1]
    if mode == "access" and len(linked) > 1:
        raise ValueError("会话包含多件事，请指明实际查阅的文件名")
    return linked


def run(args, data, now, body=""):
    command = args.command
    if command == "stop-hook":
        event = json.loads(body)
        if not isinstance(event, dict) or (event.get("hook_event_name") or event.get("hookEventName")) != "Stop":
            return
        sid = event.get("session_id") or event.get("thread_id") or event.get("conversationId")
        raw = event.get("transcript_path") or event.get("transcriptPath")
        base = Path(args.root).expanduser()
        if not base.is_absolute() or not base.is_dir() or not isinstance(raw, str) or not isinstance(sid, str):
            raise ValueError("需明确指定日志目录、会话编号和日志路径")
        path = Path(raw)
        if not path.is_absolute() or path.is_symlink() or not path.resolve().is_relative_to(base.resolve()):
            raise ValueError("日志不在授权范围内")
        if args.ag_full:
            path = path.resolve()
            if (args.kind != "antigravity" or path.name not in ("transcript.jsonl", "transcript_full.jsonl")
                    or path.parts[-4:-1] != (sid, ".system_generated", "logs")):
                raise ValueError("无法确认同一 AG 会话的完整日志位置")
            path = path.with_name("transcript_full.jsonl")
            if path.is_symlink() or not path.resolve().is_relative_to(base.resolve()):
                raise ValueError("完整日志不在授权范围内")
        args.file, args.session = path.resolve(), sid
    if command == "resume-hook":
        event = json.loads(body)
        if not isinstance(event, dict) or event.get("source") != "resume" or not event.get("session_id"):
            return
        args.id = event["session_id"]
    with closing(sqlite3.connect(data / "visits.sqlite3", timeout=10)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS topic_visits(name TEXT PRIMARY KEY,used REAL NOT NULL)")
        if command in ("import-log", "stop-hook"):
            hook = event if command == "stop-hook" else None
            for attempt in range(5):
                try:
                    evidence.import_log(data, args.kind, args.session, args.file,
                                        quiet=hook is not None, hook=hook)
                    break
                except evidence.PendingFinal:
                    if attempt == 4:
                        raise
                    time.sleep(.12)
            if hook is not None:
                print("{}")
            return
        if command == "locate":
            print(evidence.locate(data, args.session, args.line))
            return
        if command == "search-log":
            if not all(t.strip() for t in args.terms):
                raise ValueError("请提供非空关键词")
            evidence.search(data, args.terms)
            return

        entries = topics.read_all(data)
        selected = []
        if command == "put":
            put(data, entries, args, body.replace("\r\n", "\n"))
            entries = topics.read_all(data)
        elif command == "view" and args.terms:
            if not all(t.strip() for t in args.terms):
                raise ValueError("请提供非空关键词")
            selected = [t for t in entries if t.matches(args.terms)]
        elif command in ("open", "access", "resume-hook"):
            for ident in (args.ids if command == "access" else [args.id]):
                result = choose(entries, ident, command)
                if not result and command != "resume-hook":
                    raise ValueError("找不到对应事情，查找已导入的对话请用 search-log")
                selected.extend(result)
        topics.access(db, selected, now)
        listing = topics.index(db, data, entries, now)
        if command == "view" and not args.terms:
            print(listing, end="")
        elif command in ("open", "view"):
            for t in selected:
                print(f"{t.path}\nsha256 {t.revision}\n{t.text}")


def main():
    os.umask(0o077)
    args = parser().parse_args()
    body = sys.stdin.buffer.read().decode("utf-8") if args.command in ("put", "resume-hook", "stop-hook") else ""
    run(args, directory(), time.time(), body)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error, EOFError) as exc:
        raise SystemExit(str(exc))
