"""Offline smoke tests. All files are synthetic and isolated."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GuidedLearning(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name).resolve() / "演示 空间"
        self.env = dict(os.environ, GUIDED_LEARNING_HOME=str(self.data), PYTHONUTF8="1")
        self.record = {
            "label": "中位数", "kind": "observation", "evidence": "选出中间的数",
            "source": "虚构练习第一题", "assistance": "已排序", "judgment": "可继续",
            "limits": "偶数个数未验证", "reason": "初次独立回答",
        }

    def cli(self, name, *args, data=b"", ok=True):
        if isinstance(data, dict):
            data = json.dumps(data, ensure_ascii=False).encode()
        p = subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / (name + ".py")), *args],
                           input=data, cwd=self.data.parent, env=self.env, capture_output=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr.decode(errors="replace"))
        return p.stdout

    def knowledge(self, *args, **kwargs):
        data = self.cli("knowledge", *args, **kwargs)
        return json.loads(data) if data else None

    def save(self, version=0, **changes):
        return self.knowledge("record", "median", "--expect", str(version),
                              data=dict(self.record, **changes))

    def test_blank_and_repeat_init(self):
        self.assertEqual(self.knowledge("list"), [])
        self.assertFalse(self.data.exists())
        self.cli("knowledge", "init")
        self.save()
        self.cli("knowledge", "init")
        self.assertEqual(self.knowledge("list"), [{"topic": "median", "label": "中位数", "revision": 1}])
        self.assertFalse((self.data / "lessons").exists())

    def test_revisions_recheck_and_stale_writer(self):
        self.save(technical_review="旧版已核验")
        self.save(1, judgment="已纠正", reason="纠正之前的观察")
        self.knowledge("record", "median", "--expect", "1", data=self.record, ok=False)
        current = self.knowledge("show", "median")
        self.assertEqual(current["judgment"], "已纠正")
        self.assertEqual(current["technical_review"], "未核验")
        history = self.knowledge("history", "median")
        self.assertEqual([r["revision"] for r in history], [1, 2])
        self.assertEqual(history[0]["judgment"], "可继续")
        self.assertEqual(history[-1], current)

    def test_busy_lock_stays_intact(self):
        self.save()
        lock = self.data / "knowledge/median.lock"
        lock.mkdir()
        self.knowledge("record", "median", "--expect", "1", data=self.record, ok=False)
        self.assertTrue(lock.is_dir())
        self.assertEqual(self.knowledge("show", "median")["revision"], 1)

    def test_invalid_input_and_corruption(self):
        blank = json.loads((ROOT / "templates/observation.json").read_text(encoding="utf-8"))
        self.assertEqual(set(blank), set(self.record))
        for invalid in [blank, {}, dict(self.record, source=""), dict(self.record, kind="guess")]:
            self.knowledge("record", "median", "--expect", "0", data=invalid, ok=False)
        self.knowledge("record", "../escape", "--expect", "0", data=self.record, ok=False)
        self.save()
        path = self.data / "knowledge/median.json"
        path.write_bytes(b"corrupt")
        self.knowledge("record", "median", "--expect", "1", data=self.record, ok=False)
        self.assertEqual(path.read_bytes(), b"corrupt")
        self.assertFalse(path.with_suffix(".lock").exists())

    def test_withdrawal_and_explicit_restore(self):
        self.save()
        self.knowledge("withdraw", "median", "--expect", "1", data={"reason":"停用"})
        self.assertEqual(self.knowledge("list"), [])
        self.assertEqual(self.knowledge("show", "median"), {"active":False, "revision":2})
        self.knowledge("record", "median", "--expect", "2", data=self.record, ok=False)
        self.knowledge("record", "median", "--expect", "2", "--reactivate", data=self.record)
        self.assertEqual(self.knowledge("show", "median")["revision"], 3)

    def test_lesson_integrity_and_isolation(self):
        raw = "完整答案\n".encode()
        key = self.cli("lesson", "save", data=raw).decode().split()[0]
        self.assertEqual(key, hashlib.sha256(raw).hexdigest()[:16])
        self.assertFalse((self.data / "knowledge").exists())
        self.assertEqual(self.cli("lesson", "read", key), raw)
        self.assertEqual(self.cli("lesson", "save", data=raw).decode().split()[0], key)
        self.assertNotEqual(self.cli("lesson", "save", data=raw+b"v2").decode().split()[0], key)
        path = next((self.data / "lessons").glob(key+"*"))
        path.write_bytes(b"changed")
        self.cli("lesson", "read", key, ok=False)
        self.cli("lesson", "save", data=raw, ok=False)
        self.assertEqual(path.read_bytes(), b"changed")
        self.cli("lesson", "save", data=b"\n", ok=False)
        self.cli("lesson", "read", "../escape", ok=False)

    def test_local_links_and_single_entry(self):
        self.assertEqual(list(ROOT.rglob("SKILL.md")), [ROOT / "SKILL.md"])
        for file in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                if link.startswith("https://"):
                    continue
                target = (file.parent / link).resolve()
                self.assertIn(ROOT, target.parents)
                self.assertTrue(target.is_file(), link)


if __name__ == "__main__":
    unittest.main()
