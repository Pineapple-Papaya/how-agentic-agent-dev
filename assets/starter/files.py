"""安全地读写文件：不越界、不盖掉别人刚改的内容、写完回读。"""
import hashlib
import os
import tempfile
from pathlib import Path

from registry import Refused

MISSING = "missing"  # 文件还不存在时的版本号


def version_of(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


class Workspace:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, name):
        # 先算出真实位置再比较，不然 ../ 能绕出去
        path = (self.root / name).resolve()
        if path == self.root or not path.is_relative_to(self.root):
            raise Refused("只能读写工作文件夹里的文件")
        if path.name.startswith(".env"):
            raise Refused("不能读写放密钥的文件")
        return path

    def list(self):
        return sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*")
                      if p.is_file() and not any(x.startswith(".") for x in p.relative_to(self.root).parts))

    def read(self, name):
        path = self._path(name)
        if not path.exists():
            return {"name": name, "version": MISSING, "text": ""}
        try:
            text = path.read_bytes().decode("utf-8-sig")
        except UnicodeDecodeError:
            raise Refused(f"{name} 不是 UTF-8 的文字文件，请另存为 UTF-8") from None
        return {"name": name, "version": version_of(text), "text": text}

    def save(self, name, text, version):
        """version 是你上次读到的版本。对不上就拒绝，由调用者重新读取、合并后再来。"""
        path = self._path(name)
        now = self.read(name)["version"]
        if now != version:
            raise Refused(f"文件已经变了：你读到的是 {version}，现在是 {now}。请重新读取，合并后再保存")
        path.parent.mkdir(parents=True, exist_ok=True)
        # 先写临时文件再替换，中途断电也不会留下半个文件
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(text.encode("utf-8"))
            os.replace(tmp, path)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        # 回读一遍，读到的和要写的一样才算数
        back = self.read(name)
        if back["text"] != text:
            raise RuntimeError("回读的内容和要写的不一样")
        return {"name": name, "version": back["version"], "chars": len(text)}


# 核对版本和替换文件之间有一个很小的空隙。一个程序自己用没问题；
# 几个程序同时写同一个文件时，要换成数据库，或者另外加锁。


def add_file_tools(reg, ws):
    """把读写登记成工具，几个例子共用。"""
    reg.add("list_files", "列出工作文件夹里的文件", {}, ws.list)
    reg.add("read_file", "读一个文件，返回正文和版本号", {"name": ("string", "文件名")}, ws.read)
    reg.add("save_file", "保存整个文件。先用 read_file 拿到版本号；新文件的版本号写 missing",
            {"name": ("string", "文件名"), "text": ("string", "完整的新正文"),
             "version": ("string", "上次读到的版本号")}, ws.save)
