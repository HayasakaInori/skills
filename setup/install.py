"""把公开的两个 Skill 和日常规则装入当前用户的 Codex。默认只预览。"""
import argparse
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("guided-learning", "short-term-memory")
BEGIN = "<!-- HayasakaInori/skills:daily:start -->"
END = "<!-- HayasakaInori/skills:daily:end -->"


def packages():
    # 两个包各自独立。只取本次检出的提交，避免复制工作区的私人笔记、缓存和归档。
    data = subprocess.check_output(
        ["git", "-C", str(ROOT), "archive", "--format=zip", "HEAD", "--", *SKILLS])
    files = {name: {} for name in SKILLS}
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            path = Path(item.filename)
            if path.is_absolute() or ".." in path.parts or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError(f"安装包包含异常路径 {path}")
            files[path.parts[0]][Path(*path.parts[1:])] = archive.read(item)
    if not all(Path("SKILL.md") in bundle for bundle in files.values()):
        raise ValueError("请使用本仓库的完整 Git 检出，两个包都需要入口文件")
    return files


def rules_change(path):
    # Codex 同一层只读取首个非空文件。遇到覆盖文件时交给本人决定要合并到哪份。
    override = path.with_name("AGENTS.override.md")
    if override.is_symlink() or (override.exists() and override.read_bytes().strip()):
        raise ValueError(f"请先核对优先生效的 {override}，本工具不会改写它")
    if path.is_symlink():
        raise ValueError(f"请先核对全局指令链接 {path}")
    original = path.read_bytes() if path.exists() else None
    text = (original or b"").decode("utf-8").replace("\r\n", "\n")
    daily = (ROOT / "setup/daily.md").read_text(encoding="utf-8").strip()
    block = f"{BEGIN}\n{daily}\n{END}"
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1 or block not in text:
            raise ValueError(f"日常规则已有手动修改或版本差异，请对照 setup/daily.md 合并到 {path}")
        return original, b""
    return original, (("\n\n" if original else "") + block + "\n").encode("utf-8")


def missing_skills(base, codex, files):
    pending = []
    # 目录本身也可能是指向共享盘的链接。必须在复制第一个包之前核对两个落点。
    for directory in (base.parent, base, codex):
        if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
            raise ValueError(f"请先核对安装目录 {directory}")
    for name, bundle in files.items():
        dest, legacy = base / name, codex / "skills" / name
        # 同名 Skill 可能含有使用者定制的内容。先检查全部目标，不自动升级或覆盖。
        if legacy != dest and (legacy.exists() or legacy.is_symlink()):
            raise ValueError(f"另有同名目录 {legacy}，请核对实际使用的版本")
        if dest.is_symlink():
            raise ValueError(f"请先核对同名链接 {dest}")
        if not dest.exists():
            pending.append(name)
            continue
        for relative, content in bundle.items():
            file = dest / relative
            if (any((dest / part).is_symlink() for part in (relative, *relative.parents))
                    or not file.is_file() or file.read_bytes() != content):
                raise ValueError(f"已有安装与此版本不同，请先核对 {file}")
    return pending


def install(base, files, pending, path, original, extra):
    for name in pending:
        base.mkdir(parents=True, exist_ok=True)
        # 准备完成后再让客户端发现新目录，安装中断也不会留下半个 Skill。
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            staged = Path(tmp) / name
            for relative, content in files[name].items():
                target = staged / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
            staged.rename(base / name)
    if extra:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        # 只追加，保留原有字节和权限。首次创建时用独占模式，避免覆盖同时创建的文件。
        if original is None:
            with path.open("xb") as f:
                f.write(extra)
        else:
            with path.open("r+b") as f:
                f.seek(0)
                if f.read() != original:
                    raise ValueError("安装期间全局指令有变动，请重新预览")
                f.seek(0, os.SEEK_END)
                f.write(extra)


def smoke(base):
    # 即使用户已有数据目录环境变量，验收也只能在临时目录中读写虚构例子。
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        env = dict(os.environ, HOME=str(root), USERPROFILE=str(root),
                   GUIDED_LEARNING_HOME=str(root / "learning"),
                   SHORT_TERM_MEMORY_HOME=str(root / "progress"))

        def run(script, *args, body=""):
            return subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8",
                                   str(base / script), *args], input=body, capture_output=True,
                                  encoding="utf-8", cwd=root, env=env, check=True).stdout

        knowledge = "guided-learning/scripts/knowledge.py"
        progress = "short-term-memory/scripts/recent.py"
        sample = dict(label="排序练习", kind="observation", evidence="独立选出了中间的数",
                      source="虚构例题", assistance="已排序", judgment="可以尝试未排序的例子",
                      limits="未验证偶数个数", reason="演示首次记录")
        run(knowledge, "init")
        run(knowledge, "record", "demo", "--expect", "0", body=json.dumps(sample))
        note = ("# 排序练习\n\n进度时间：2025-01-01T09:00:00+08:00\n\n## 当前进度\n\n"
                "已做完第一题，下次讨论偶数个数。\n\n虚构例题。\n\n## 历史决策\n")
        run(progress, "put", "排序练习", "--expect", "new", body=note)
        # 换进程通过实际查阅入口找回，避免把写入成功误报为可以续接。
        if (sample["evidence"] not in run(knowledge, "show", "demo")
                or "下次讨论偶数个数" not in run(progress, "view", "排序练习")):
            raise ValueError("未能从临时记录找回学习证据或下一步")


def main():
    # 先确认两个包的运行条件，避免安装完成后才发现本机无法读取记录。
    if sys.version_info < (3, 9):
        raise ValueError("请使用 Python 3.9 或更高版本")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", choices=("plan", "install", "check"), default="plan")
    action = parser.parse_args().action
    home = Path.home()
    base = home / ".agents/skills"
    codex = Path(os.getenv("CODEX_HOME") or home / ".codex").expanduser()
    if not codex.is_absolute():
        raise ValueError("请使用绝对路径设置 CODEX_HOME")
    path = codex / "AGENTS.md"
    files = packages()
    pending = missing_skills(base, codex, files)
    original, extra = rules_change(path)
    for name in SKILLS:
        print("待安装" if name in pending else "已有相同文件", base / name)
    print("待追加日常规则" if extra else "已有日常规则", path)
    if action == "plan":
        print("仅预览。不会配置回调、导入会话或授予记录权限。")
        return
    if action == "install":
        install(base, files, pending, path, original, extra)
    if missing_skills(base, codex, files) or rules_change(path)[1]:
        raise ValueError("安装尚未完成，请先运行 install")
    smoke(base)
    print("两个包和日常规则已就位，临时知识与进度已跨进程读回。新会话中的实际表现需另行检查。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        sys.exit(f"未完成。{exc}")
