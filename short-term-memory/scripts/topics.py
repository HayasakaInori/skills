"""Read authored Markdown, keeping activity windows separate from progress."""
from dataclasses import dataclass
from datetime import datetime
import hashlib
import os
from pathlib import Path
import re
import tempfile

TTL = 7 * 86400
SOURCE = re.compile(r"<!-- 会话 ([A-Za-z0-9][A-Za-z0-9_.@-]{0,127}) 原始 L([1-9]\d*) -->")
STAMP = re.compile(r"^进度时间[：:][ \t]*(\S+)[ \t]*$", re.M)


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("时间须带时区")
    return parsed.timestamp()


def atomic(path, text):
    if path.is_symlink():
        raise ValueError("不能写入符号链接")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            stream.write(text.encode("utf-8"))
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def filename(name):
    stem = name[:-3] if name.endswith(".md") else name
    if not re.fullmatch(r"[\w][\w .()-]{0,119}", stem) or stem.endswith((" ", ".")):
        raise ValueError("请用字母、汉字或数字开头的简短文件名，不含路径")
    return stem + ".md"


@dataclass
class Topic:
    path: Path
    text: str
    progress: str
    updated: float
    sources: dict

    @property
    def revision(self):
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()

    @classmethod
    def parse(cls, path, body):
        date = STAMP.findall(body)
        summary = re.search(r"^## 当前进度[ \t]*\n\s*([^\n]+)", body, re.M)
        if not re.match(r"^# [^\n]+", body) or len(date) != 1 or not summary or summary[1].startswith("#"):
            raise ValueError(f"{path.name} 缺少标题、唯一进度时间或当前进度")
        refs = {}
        for sid, line in SOURCE.findall(body):
            refs[sid] = max(int(line), refs.get(sid, 0))
        return cls(path, body, summary[1].strip(), timestamp(date[0]), refs)

    def matches(self, terms):
        text = (self.path.stem + "\n" + self.text).casefold()
        return any(term.casefold() in text for term in terms)


def read_all(data):
    entries = []
    for path in sorted((data / "事情").glob("*.md")):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"不是普通文件 {path.name}")
        filename(path.name)
        entries.append(Topic.parse(path, path.read_bytes().decode("utf-8").replace("\r\n", "\n")))
    return entries


def index(con, data, entries, now):
    visits = dict(con.execute("SELECT name,used FROM topic_visits"))
    current = [(max(t.updated, visits.get(t.path.name, 0)), t) for t in entries]
    lines = ["# 最近的事情", "", "七天内有进展或被查阅。访问时间只用于排序和续期。", ""]
    for used, topic in sorted(current, key=lambda pair: (-pair[0], pair[1].path.name)):
        if now < used + TTL:
            stamp = STAMP.search(topic.text)[1]
            lines.append(f"- [{topic.path.stem}](<事情/{topic.path.name}>) · {stamp} · {topic.progress}")
    output = "\n".join(lines) + "\n"
    atomic(data / "最近对话.md", output)
    return output


def access(con, entries, now):
    con.executemany("""INSERT INTO topic_visits(name,used) VALUES(?,?)
        ON CONFLICT(name) DO UPDATE SET used=max(used,excluded.used)""",
        [(topic.path.name, now) for topic in entries])
