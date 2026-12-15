"""Private, local files only. No network or background processes."""
import os
from pathlib import Path
import tempfile


def folder(name, *, create=False):
    setting = os.environ.get("GUIDED_LEARNING_HOME")
    base = Path(setting).expanduser() if setting else Path.home() / ".local/share/guided-learning"
    if not base.is_absolute():
        raise SystemExit("GUIDED_LEARNING_HOME 必须为绝对路径")
    base = base.resolve()
    target = base / name
    if target.is_symlink():
        raise SystemExit("数据子目录不能是符号链接")
    actual = target.resolve()
    if Path(__file__).resolve().parents[1] in (actual, *actual.parents):
        raise SystemExit("请将数据目录放在 Skill 之外")
    if create:
        target.mkdir(mode=0o700, parents=True, exist_ok=True)
    return target


def write_snapshot(path, data):
    """Replace a complete topic only after successful serialization, under caller's lock."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        name = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            tmp.close()
            name.unlink(missing_ok=True)
            raise
    try:
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)
