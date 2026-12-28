"""查资料：切段、按词查找、围着命中的地方回读原文。只用自带的库。"""
import math
import re
from collections import Counter

from registry import Refused


def words(text):
    """中文没有空格，就用相邻两个字当一个词；英文和数字按整词。"""
    out = [w.lower() for w in re.findall(r"[A-Za-z0-9_]+", text)]
    for run in re.findall(r"[\u4e00-\u9fff]+", text):
        out += [run[i:i + 2] for i in range(len(run) - 1)] or [run]
    return out


class Library:
    def __init__(self, ws, size=420, overlap=100):
        self.ws, self.size, self.step = ws, size, size - overlap

    def _chunks(self, only=None):
        for name in self.ws.list():
            if not name.lower().endswith((".md", ".txt")) or (only and only not in name):
                continue
            doc = self.ws.read(name)
            for start in range(0, max(len(doc["text"]), 1), self.step):
                yield {"name": name, "version": doc["version"], "start": start,
                       "end": min(start + self.size, len(doc["text"])),
                       "text": doc["text"][start:start + self.size]}
                if start + self.size >= len(doc["text"]):
                    break

    def search(self, query, only=""):
        """返回前 5 段。only 是文件名里要有的字，城市、年份这类硬条件用它先筛掉。"""
        chunks = list(self._chunks(only))
        counts = [Counter(words(c["text"])) for c in chunks]
        average = sum(sum(c.values()) for c in counts) / max(len(counts), 1) or 1
        scored = []
        for chunk, count in zip(chunks, counts):
            score, length = 0.0, sum(count.values())
            for w in set(words(query)):
                having = sum(w in c for c in counts)
                if count[w]:
                    rare = math.log(1 + (len(chunks) - having + 0.5) / (having + 0.5))
                    score += rare * count[w] * 2.5 / (count[w] + 1.5 * (0.25 + 0.75 * length / average))
            if score > 0:
                scored.append((score, chunk))
        scored.sort(key=lambda x: -x[0])
        files = sorted({c["name"] for c in chunks})
        # 一起说清查了哪里。没查到只代表这几个词没碰上，不代表资料里没有
        return {"searched_files": files, "searched_words": query,
                "hits": [{**c, "score": round(s, 2)} for s, c in scored[:5]],
                "note": "" if scored else "这几个词没有查到。换个说法再查，或者直接读文件，再下结论"}

    def read_source(self, name, start, end, version):
        """按位置读原文。文件改过，旧位置就作废。"""
        doc = self.ws.read(name)
        if doc["version"] != version:
            raise Refused(f"{name} 已经改过，请重新查找")
        if not 0 <= start < end or end - start > 2000:
            raise Refused("一次最多读 2000 个字，起点要小于终点")
        return {**doc, "start": start, "end": min(end, len(doc["text"])), "text": doc["text"][start:end]}


def add_search_tools(reg, lib):
    reg.add("search", "在资料里查找，返回片段、文件名、位置和版本",
            {"query": ("string", "要找的词"), "only": ("string", "只查文件名里有这几个字的，不限就写空字符串")}, lib.search)
    reg.add("read_source", "按位置回读原文，一次最多 2000 字。回答前先读到完整的句子",
            {"name": ("string", "文件名"), "start": ("integer", "起点"), "end": ("integer", "终点"),
             "version": ("string", "查找时给出的版本")}, lib.read_source)
