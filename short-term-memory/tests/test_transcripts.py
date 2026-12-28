"""Black-box tests for the installed commands. All logs are synthetic."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/recent.py"
TIME = "2025-01-01T12:00:00Z"


def codex(text, role="user", phase=None):
    p = dict(type="message", role=role, content=[dict(type="text", text=text)])
    if phase:
        p["phase"] = phase
    return dict(timestamp=TIME, type="response_item", payload=p)


def completed(text, role="UserMessage", phase=None):
    item = dict(type=role, content=[dict(type="text", text=text)])
    if phase:
        item["phase"] = phase
    return dict(timestamp=TIME, type="event_msg", payload=dict(type="item_completed", item=item))


def annotated(request):
    rows = [{"text": "第一节\n原有三人", "annotation": "改成四人。", "source": {"id": "private-id"}},
            {"text": "第二节的日期", "annotation": "保持原样。"}]
    return ("# Response annotations:\n<response-annotations>\n" + json.dumps(rows, ensure_ascii=False)
            + "\n</response-annotations>\n\n## My request:\n" + request)


class Transcripts(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.data = self.root / "private"
        self.source = self.root / "sample.jsonl"
        self.doc = self.data / "来源/sample.md"
        self.env = dict(os.environ, HOME=str(self.root), SHORT_TERM_MEMORY_HOME=str(self.data),
                        PYTHONUTF8="1")

    def run_cli(self, *args, body="", ok=True):
        p = subprocess.run([sys.executable, "-B", SCRIPT, *args], cwd=self.root, env=self.env,
                           input=body.encode(), capture_output=True, timeout=15)
        self.assertEqual(p.returncode == 0, ok, p.stderr.decode())
        return p.stdout.decode()

    def add(self, *items):
        with self.source.open("ab") as f:
            for obj in items:
                f.write((json.dumps(obj, ensure_ascii=False) + "\n").encode())

    def load(self, kind="codex", ok=True):
        before = self.source.read_bytes()
        result = self.run_cli("import-log", kind, "sample", self.source, ok=ok)
        self.assertEqual(before, self.source.read_bytes())
        return json.loads(result) if ok else None

    def test_selection_and_comments_survive_with_or_without_request(self):
        for request in ("请核对全部事项。", ""):
            with self.subTest(request=request):
                self.doc.unlink(missing_ok=True)
                self.source.unlink(missing_ok=True)
                value = annotated(request)
                self.add(codex(value), completed(value), completed("好的", "AgentMessage", "final_answer"),
                         codex("好的", "assistant", "final_answer"))
                self.assertEqual(self.load()["messages"], 2)
                text = self.doc.read_text()
                for fragment in ("第一节", "原有三人", "改成四人。", "第二节的日期", "保持原样。", "好的"):
                    self.assertEqual(text.count(fragment), 1, fragment)
                if request:
                    self.assertIn(request, text)
                self.assertNotIn("private-id", text)
                self.assertIn("原始 L1", self.run_cli("locate", "sample", "1"))
                self.assertIn("原有三人", self.run_cli("search-log", "原有三人"))
                self.assertEqual(list((self.data / "事情").iterdir()), [])

    def test_completed_only_and_repeated_turns(self):
        self.add(completed("再看"), completed("这一步", "AgentMessage", "commentary"),
                 completed("结论", "AgentMessage", "final_answer"),
                 codex("再看"), completed("再看"), codex("结论", "assistant"), completed("结论", "AgentMessage"))
        self.assertEqual(self.load()["messages"], 4)
        s = self.doc.read_text()
        self.assertNotIn("这一步", s)
        self.assertEqual(s.count("再看"), 2)
        self.assertEqual(s.count("结论"), 2)

    def test_append_replay_and_refuse_changed_prefix(self):
        self.add(codex("开头"), codex("长" * 100000, "assistant"))
        self.load()
        old = self.doc.read_bytes()
        ref = self.run_cli("locate", "sample", "1")
        with self.doc.open("rb") as held:
            self.add(codex("收尾"))
            self.load()
            self.assertEqual(os.fstat(held.fileno()).st_ino, self.doc.stat().st_ino)
            self.assertEqual(held.read(), self.doc.read_bytes())
        self.assertTrue(self.doc.read_bytes().startswith(old))
        self.assertEqual(ref, self.run_cli("locate", "sample", "1"))
        stamp = self.doc.stat().st_mtime_ns
        self.load()
        self.assertEqual(stamp, self.doc.stat().st_mtime_ns)
        saved = self.doc.read_bytes()
        self.source.write_bytes(self.source.read_bytes().replace("开头".encode(), "改写了开头".encode()))
        self.load(ok=False)
        self.assertEqual(self.doc.read_bytes(), saved)

    def test_mixed_blocks_retain_only_visible_text(self):
        self.add(dict(type="user", timestamp=TIME, message={"content": [
            {"type": "tool_result", "content": "秘密返回值"}, {"type": "text", "text": "问题"}]}),
            dict(type="assistant", timestamp=TIME, message={"stop_reason": "tool_use", "content": [
                {"type": "thinking", "thinking": "内部过程"}, {"type": "text", "text": "前半句"},
                {"type": "tool_use", "input": "秘密参数"}, {"type": "text", "text": "后半句"}]}))
        self.assertEqual(self.load("claude")["messages"], 2)
        s = self.doc.read_text()
        for term in ("问题", "前半句", "后半句"):
            self.assertIn(term, s)
        for term in ("秘密", "内部过程"):
            self.assertNotIn(term, s)

    def test_literal_tags_in_selection_and_request(self):
        value = annotated("保留 ## My request: 字样").replace("第一节", "正文 </response-annotations> 标签")
        self.add(codex(value))
        self.assertEqual(self.load()["malformed"], 0)
        text = self.doc.read_text()
        self.assertIn("正文 </response-annotations> 标签", text)
        self.assertIn("保留 ## My request: 字样", text)

    def test_second_copy_arriving_after_stop_preserves_first_citation(self):
        self.add(codex("开头"), completed("结论", "AgentMessage", "final_answer"))
        self.load()
        before = self.doc.read_bytes()
        ref = self.run_cli("locate", "sample", "2")
        self.add(codex("结论\n<oai-mem-citation>metadata</oai-mem-citation>", "assistant", "final_answer"))
        self.assertEqual(self.load()["messages"], 2)
        self.assertEqual(before, self.doc.read_bytes())
        self.assertEqual(ref, self.run_cli("locate", "sample", "2"))

    def test_retry_finishes_a_torn_multibyte_character(self):
        self.add(codex("开头"), codex("第三句", "assistant"))
        self.load()
        expected = self.doc.read_bytes()
        with self.doc.open("r+b") as f:
            f.truncate(expected.index("句".encode()) + 1)
        self.load()
        self.assertEqual(self.doc.read_bytes(), expected)

    def test_concurrent_stop_and_manual_import(self):
        self.add(codex("开头"))
        self.load()
        self.add(codex("下一句"))
        hook = json.dumps(dict(hook_event_name="Stop", transcript_path=str(self.source), session_id="sample"))
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=4) as tasks:
            futures = [tasks.submit(self.run_cli, "stop-hook", "codex", "--root", self.root, body=hook)
                       for _ in range(3)]
            self.load()
            for future in futures:
                self.assertEqual(future.result(), "{}\n")
        self.assertEqual(self.doc.read_text().count("下一句"), 1)

    def test_stop_replay_does_not_rewrite_or_change_topics(self):
        self.add(codex("授权文件"))
        hook = json.dumps(dict(hook_event_name="Stop", transcript_path=str(self.source), session_id="sample"))
        args = ("stop-hook", "codex", "--root", self.root)
        self.assertEqual(self.run_cli(*args, body=hook), "{}\n")
        with self.doc.open("rb") as f:
            self.add(codex("新内容"))
            self.assertEqual(self.run_cli(*args, body=hook), "{}\n")
            self.assertEqual(os.fstat(f.fileno()).st_ino, self.doc.stat().st_ino)
        self.run_cli(*args, body=hook)
        self.assertEqual(self.doc.read_text().count("新内容"), 1)
        self.assertEqual(list((self.data / "事情").iterdir()), [])
        self.run_cli("sync")
        listing = self.data / "最近对话.md"
        when = listing.stat().st_mtime_ns
        self.run_cli("sync")
        self.assertEqual(listing.stat().st_mtime_ns, when)

    def test_stop_waits_for_new_final_and_checks_session(self):
        args = ("stop-hook", "codex", "--root", self.root)
        hook = dict(hook_event_name="Stop", transcript_path=str(self.source), session_id="sample",
                    last_assistant_message="一样的答复")
        self.add(dict(type="session_meta", payload={"id": "sample"}), codex("第一个问题"),
                 codex("一样的答复", "assistant", "final_answer"))
        self.run_cli(*args, body=json.dumps(hook))
        before = self.doc.read_bytes()
        self.add(codex("第二个问题"), completed("一样的答复", "AgentMessage", "commentary"))
        self.run_cli(*args, body=json.dumps(hook), ok=False)
        self.assertEqual(self.doc.read_bytes(), before)
        self.add(completed("一样的答复", "AgentMessage", "final_answer"))
        self.assertEqual(self.run_cli(*args, body=json.dumps(hook)), "{}\n")
        self.assertEqual(self.doc.read_text().count("一样的答复"), 2)
        hook["session_id"] = "other"
        self.run_cli(*args, body=json.dumps(hook), ok=False)
        self.assertFalse((self.doc.parent / "other.md").exists())

    def test_full_ag_transcript_requires_opt_in_and_same_authorized_conversation(self):
        folder = self.root / "brain" / "sample" / ".system_generated" / "logs"
        folder.mkdir(parents=True)
        compact = folder / "transcript.jsonl"
        full = folder / "transcript_full.jsonl"
        for path, text in ((compact, "节选"), (full, "完整的回答")):
            obj = dict(type="PLANNER_RESPONSE", source="MODEL", content=text, created_at=TIME)
            path.write_text(json.dumps(obj) + "\n")
        args = ("stop-hook", "antigravity", "--root", self.root / "brain")
        event = dict(hookEventName="Stop", conversationId="sample", transcriptPath=str(compact))
        self.run_cli(*args, body=json.dumps(event))
        self.assertIn("节选", self.doc.read_text())
        self.assertNotIn("完整的回答", self.doc.read_text())
        self.doc.unlink()
        self.run_cli(*args, "--ag-full", body=json.dumps(event))
        self.assertIn("完整的回答", self.doc.read_text())
        event["conversationId"] = "other"
        self.run_cli(*args, "--ag-full", body=json.dumps(event), ok=False)
        self.assertFalse((self.doc.parent / "other.md").exists())
        event["conversationId"] = "sample"
        full.unlink()
        self.run_cli(*args, "--ag-full", body=json.dumps(event), ok=False)
        if os.name != "nt":
            full.symlink_to(self.root / "outside.jsonl")
            full.resolve().write_bytes(compact.read_bytes())
            self.run_cli(*args, "--ag-full", body=json.dumps(event), ok=False)
        self.assertIn("完整的回答", self.doc.read_text())
