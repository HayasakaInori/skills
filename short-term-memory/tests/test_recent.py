"""Use fabricated logs and isolated memory directories only."""
import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import recent
import topics

TIME = "2025-01-01T10:00:00+08:00"
T = topics.timestamp(TIME)


def note(label="图书", stamp=TIME, ref="", decision=""):
    return f"# {label}\n进度时间：{stamp}\n\n## 当前进度\n\n{label}待核对。\n{ref}\n\n## 历史决策\n{decision}\n"


def event(role, text):
    return {"role": role, "text": text, "timestamp": TIME}


class Memory(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.data = self.root / "独立 存储"
        self.log = self.root / "demo.jsonl"
        self.env = dict(os.environ, SHORT_TERM_MEMORY_HOME=str(self.data), PYTHONUTF8="1")
        self.cli("sync")

    def cli(self, *args, body="", ok=True):
        result = subprocess.run([sys.executable, "-B", ROOT/"scripts/recent.py", *args],
                                cwd=self.root, env=self.env, input=body.encode(), capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr.decode())
        return result.stdout.decode()

    def at(self, when, *args, body=""):
        with patch("sys.stdout", new_callable=io.StringIO) as capture:
            recent.run(recent.parser().parse_args(args), self.data, when, body)
            return capture.getvalue()

    def add(self, name, body):
        return self.cli("put", name, "--expect", "new", body=body).split("sha256 ")[1].strip()

    def log_rows(self, *rows):
        self.log.write_bytes(b"".join(json.dumps(r).encode()+b"\n" for r in rows))

    def test_expire_reopen_and_no_false_progress(self):
        body = note(decision="决定采用蓝色")
        self.add("图书", body)
        self.add("绘画", note("绘画"))
        moment = T + topics.TTL
        self.assertIn("图书待核对", self.at(moment - 1, "view"))
        self.assertNotIn("图书待核对", self.at(moment, "view"))
        self.assertEqual(self.at(moment + 1, "view", "无关"), "")
        self.assertIn("采用蓝色", self.at(moment + 2, "view", "采用蓝色"))
        listing = self.at(moment + 3, "view")
        self.assertIn(TIME, listing)
        self.assertNotIn("绘画", listing)
        self.at(moment + 10, "sync")
        self.assertNotIn("图书", self.at(moment + 2 + topics.TTL, "view"))
        self.assertIn("图书", self.at(moment + topics.TTL + 3, "open", "图书.md"))
        self.assertEqual((self.data/"事情/图书.md").read_bytes(), body.encode())

    def test_old_material_and_concurrent_edit(self):
        original = note(decision="原决定")
        key = self.add("图书", original)
        self.assertEqual(key, hashlib.sha256(original.encode()).hexdigest())
        for wrong in [note(stamp=TIME[:19]), note(stamp=TIME.replace("2025", "2024")),
                      note("其他", decision="原决定"), note(decision="删改")]:
            self.cli("put", "图书", "--expect", key, body=wrong, ok=False)
        changed = note(stamp=TIME.replace("10:", "11:"), decision="原决定\n新决定替代原决定")
        self.cli("put", "图书", "--expect", key, body=changed)
        self.cli("put", "图书", "--expect", key, body=original, ok=False)
        self.assertIn(changed, self.cli("open", "图书"))
        self.cli("put", "../escape", "--expect", "new", body=original, ok=False)

    def test_linked_session_scope(self):
        self.log_rows(event("user", "选蓝色"), event("assistant", "已检查"), event("user", "改字体"))
        self.cli("import-log", "plain", "s1", str(self.log))
        for i, name in [(1, "调色"), (3, "字体")]:
            ref = self.cli("locate", "s1", str(i)).strip()
            self.add(name, note(name, ref=ref))
        now = T + topics.TTL + 10
        self.at(now, "resume-hook", body='{"source":"resume","session_id":"s1"}')
        self.assertIn("字体", self.at(now, "view"))
        self.assertNotIn("调色", self.at(now, "view"))
        self.cli("access", "搜索", "s1", ok=False)
        self.at(now+1, "open", "s1")
        self.assertIn("调色", self.at(now+1, "view"))
        self.at(now+topics.TTL+2, "access", "打开", "调色")
        self.assertNotIn("字体", self.at(now+topics.TTL+3, "view"))

    def test_append_partial_rewrite_and_physical_lines(self):
        self.log_rows({}, event("user", "确实要蓝色吗？"))
        self.cli("import-log", "plain", "demo", str(self.log))
        ref = self.cli("locate", "demo", "2")
        self.assertIn("原始 L2", ref)
        self.assertIn("user", ref)
        with self.log.open("ab") as f:
            f.write(json.dumps(event("assistant", "建议")).encode())
        self.assertTrue(json.loads(self.cli("import-log", "plain", "demo", str(self.log)))["partial_tail"])
        self.assertEqual(self.cli("search-log", "建议"), "")
        with self.log.open("ab") as f:
            f.write(b"\n")
        self.cli("import-log", "plain", "demo", str(self.log))
        self.assertEqual(self.cli("locate", "demo", "2"), ref)
        self.assertEqual(json.loads(self.cli("search-log", "建议"))["role"], "assistant")
        self.log_rows(event("user", "换了内容"))
        self.cli("import-log", "plain", "demo", str(self.log), ok=False)
        self.assertIn("蓝色", self.cli("search-log", "蓝色"))
        self.cli("locate", "demo", "1", ok=False)
        self.assertEqual(list((self.data / "事情").iterdir()), [])

    def test_supported_sources_filter_noise(self):
        for kind, user, noise in [
            ("codex", {"type":"response_item", "timestamp":TIME,
                       "payload":{"type":"message","role":"user","content":[{"type":"input_text","text":"苹果"}]}},
             {"type":"response_item","timestamp":TIME,"payload":{"type":"function_call_output","output":"隐藏"}}),
            ("claude", {"timestamp":TIME,"type":"user","message":{"content":"苹果"}},
             {"timestamp":TIME,"type":"assistant","message":{"content":[{"type":"thinking","text":"隐藏"}]}}),
            ("antigravity", {"created_at":TIME,"type":"USER_INPUT","source":"USER_EXPLICIT",
              "content":"<USER_REQUEST>苹果</USER_REQUEST><ADDITIONAL_METADATA>隐藏"},
             {"created_at":TIME,"type":"PLANNER_RESPONSE","source":"MODEL","thinking":"隐藏"})]:
            self.log_rows(noise, user)
            self.cli("import-log",kind,kind,str(self.log))
            self.assertIn("原始 L2", self.cli("locate",kind,"2"))
            self.cli("locate",kind,"1",ok=False)
        self.assertEqual(len(self.cli("search-log","苹果").splitlines()),3)
        self.assertEqual(self.cli("search-log","隐藏"),"")

    def test_stop_requires_allowed_path(self):
        safe = self.root / "allowed"
        safe.mkdir()
        self.log_rows({"timestamp":TIME,"type":"user","message":{"content":"苹果"}})
        args = ("stop-hook","claude","--root",str(safe))
        body = json.dumps({"hook_event_name":"Stop","session_id":"s2","transcript_path":str(self.log)})
        self.cli(*args,body=body,ok=False)
        self.assertFalse((self.data/"来源/s2.md").exists())
        self.assertEqual(self.cli(*args[:-1],str(self.root),body=body).strip(),"{}")
        self.assertIn("苹果",self.cli("search-log","苹果"))

    def test_no_background_import(self):
        self.log_rows(event("user","无授权"))
        self.cli("sync")
        self.cli("view","无授权")
        self.assertEqual(self.cli("search-log","无授权"),"")
        self.cli("view", "", ok=False)
        self.cli("import-log","plain","../else",str(self.log),ok=False)
        with sqlite3.connect(self.data/"visits.sqlite3") as db:
            self.assertEqual(db.execute("SELECT count(*) FROM topic_visits").fetchone()[0],0)


if __name__ == "__main__":
    unittest.main()
