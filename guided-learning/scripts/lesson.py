"""Save or check a lesson by its content digest."""
import hashlib
import os
import re
import sys

from storage import folder


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save():
    data = sys.stdin.buffer.read()
    if not data.decode("utf-8").strip():
        raise SystemExit("备课稿为空")
    key = digest(data)
    path = folder("lessons", create=True) / (key + ".md")
    try:
        with path.open("xb") as stream:
            stream.write(data)
    except FileExistsError:
        if path.is_symlink() or not path.is_file() or path.read_bytes() != data:
            raise SystemExit("原文件与摘要不符，未覆盖")
    print(key[:16], path)


def read(key):
    if not re.fullmatch("[0-9a-f]{16}", key):
        raise SystemExit("需要 16 位备课编号")
    hits = list(folder("lessons").glob(key + "*.md"))
    if len(hits) != 1 or hits[0].is_symlink() or not hits[0].is_file():
        raise SystemExit("无法唯一定位备课稿")
    path = hits[0]
    data = path.read_bytes()
    if digest(data) != path.stem:
        raise SystemExit("内容与原摘要不符")
    sys.stdout.buffer.write(data)


if __name__ == "__main__":
    os.umask(0o077)
    if sys.argv[1:] == ["save"]:
        save()
    elif len(sys.argv) == 3 and sys.argv[1] == "read":
        read(sys.argv[2])
    else:
        raise SystemExit("lesson.py save 或 lesson.py read 编号")
