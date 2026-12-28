"""Byte-preserving archive updates under the caller's exclusive writer lock."""
import os
from pathlib import Path
import stat
import tempfile


def replace_bytes(path, data):
    if path.is_symlink():
        raise ValueError("拒绝写入符号链接")
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(stream.name)
    try:
        with stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def save_bytes(path, data, *, rebuild=False):
    """Verify the actual saved bytes, even if the source grew after an edit.

    Comparing bytes lets a retry complete a torn UTF-8 suffix. Independent
    imports must never overwrite a divergent source under an existing ID.
    """
    if path.is_symlink():
        raise ValueError("拒绝写入符号链接")
    if not path.exists():
        replace_bytes(path, data)
        return
    if not path.is_file():
        raise ValueError("整理稿路径必须是普通文件")
    old = path.read_bytes()
    if data == old:
        return
    if not data.startswith(old):
        if not rebuild:
            raise ValueError("原有内容发生变化，请另用会话编号，保留旧引用")
        replace_bytes(path, data)
        return
    # Verify the opened file again, since the name might have been replaced.
    flags = os.O_RDWR | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), "r+b", buffering=0) as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or info.st_size != len(old) or stream.read() != old):
            raise ValueError("整理稿已变化，停止写入")
        remaining = memoryview(data)[len(old):]
        while remaining:
            size = stream.write(remaining)
            if not size:
                raise OSError("追加整理稿未完成")
            remaining = remaining[size:]
        os.fsync(stream.fileno())
