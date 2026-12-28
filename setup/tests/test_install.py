"""Run the documented commands in a private home, without personal data."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "install.py"


class Install(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve() / "临时 用户"
        self.home.mkdir()
        self.config = self.home / "自定义 Codex"
        self.rules = self.config / "AGENTS.md"
        self.skills = self.home / ".agents/skills"
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        CODEX_HOME=str(self.config), PYTHONUTF8="1",
                        GUIDED_LEARNING_HOME=str(self.home / "知识"),
                        SHORT_TERM_MEMORY_HOME=str(self.home / "进度"))

    def command(self, *args, success=True):
        p = subprocess.run([sys.executable, "-B", str(SCRIPT), *args], cwd=self.home,
                           env=self.env, text=True, capture_output=True)
        self.assertEqual(p.returncode == 0, success, p.stderr + p.stdout)
        return p.stdout + p.stderr

    def test_fresh_install(self):
        self.command()
        self.command("check", success=False)
        self.assertEqual(list(self.home.iterdir()), [])
        self.command("install")
        self.command("check")
        self.assertEqual({d.name for d in self.skills.iterdir()}, {"guided-learning", "short-term-memory"})
        for skill in self.skills.iterdir():
            self.assertTrue((skill / "SKILL.md").is_file())
        self.assertIn("$guided-learning", self.rules.read_text(encoding="utf-8"))
        self.assertIn("$short-term-memory", self.rules.read_text(encoding="utf-8"))
        self.assertEqual(list(self.config.iterdir()), [self.rules])
        self.assertEqual(set(self.home.iterdir()), {self.config, self.home / ".agents"})

    def test_redirected_skills_root(self):
        destination = self.home / "共享区"
        destination.mkdir()
        self.skills.parent.mkdir()
        self.skills.symlink_to(destination, target_is_directory=True)
        self.command("install", success=False)
        self.assertEqual(list(destination.iterdir()), [])
        self.assertFalse(self.rules.exists())

    def test_existing_preferences_and_opt_in_survive_reinstall(self):
        self.config.mkdir()
        original = "个人约定\r\n请用中文回答".encode()
        self.rules.write_bytes(original)
        hooks = self.config / "hooks.json"
        hooks.write_bytes(b'{"hooks": {}}\n')
        self.command("install")
        self.assertTrue(self.rules.read_bytes().startswith(original))
        with self.rules.open("ab") as f:
            f.write("\n只为我的排序练习保存进度。\n".encode())
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns)
                  for p in self.home.rglob("*") if p.is_file()}
        self.command("install")
        self.command("check")
        after = {p: (p.read_bytes(), p.stat().st_mtime_ns)
                 for p in self.home.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(hooks.read_bytes(), b'{"hooks": {}}\n')

    def test_overrides_and_existing_skill_are_preserved(self):
        self.config.mkdir()
        override = self.config / "AGENTS.override.md"
        override.write_bytes(b"private")
        self.command("install", success=False)
        self.assertEqual(override.read_bytes(), b"private")
        self.assertFalse(self.skills.exists())
        override.unlink()
        custom = self.skills / "short-term-memory/SKILL.md"
        custom.parent.mkdir(parents=True)
        custom.write_bytes(b"custom")
        self.command("install", success=False)
        self.assertFalse((self.skills / "guided-learning").exists())
        self.assertFalse(self.rules.exists())
        self.assertEqual(custom.read_bytes(), b"custom")

    def test_no_duplicate_rules_after_local_edits(self):
        self.command("install")
        edited = self.rules.read_bytes().replace(b"$guided-learning", b"$custom")
        self.rules.write_bytes(edited)
        self.command("install", success=False)
        self.command("check", success=False)
        self.assertEqual(self.rules.read_bytes(), edited)

    def test_integrity_covers_the_installed_scripts(self):
        self.command("install")
        file = self.skills / "guided-learning/scripts/knowledge.py"
        file.write_bytes(b"raise SystemExit(0)\n")
        self.command("check", success=False)
        self.command("install", success=False)
        self.assertEqual(file.read_bytes(), b"raise SystemExit(0)\n")


if __name__ == "__main__":
    unittest.main()
