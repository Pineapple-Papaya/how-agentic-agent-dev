"""决定这一次给模型看什么。完整历史一直留着，每次调用前重新拼一份。"""
import hashlib
import json

from registry import Refused


class TooLong(Exception):
    """必须带的都放不下。明确停下，不偷偷删内容。"""


def estimate(obj):
    """粗略估 token：一个汉字算 1，其他字符 3.5 个算 1。只用来比大小，不能当账单。"""
    text = json.dumps(obj, ensure_ascii=False)
    wide = sum(ord(c) > 127 for c in text)
    return int(wide + (len(text) - wide) / 3.5) + 1


class Context:
    def __init__(self, limit=6000, reserve=1500, preview=200, long_result=500, keep=(), expired=None):
        self.room = limit - reserve            # 给回答留出 reserve
        self.preview, self.long_result = preview, long_result
        self.keep = set(keep)                  # 这些工具的结果不压缩，例如又短又全程要用的手册
        self.expired = expired                 # 给它一份工具结果，返回 True 表示依据已经过期
        self.state, self.archive, self.report = {}, {}, {}

    def set_rule(self, key, value, source):
        """用户的要求单独存，不靠聊天记录留住。value 为 None 表示撤回。"""
        self.state[key] = {"value": value, "source": source}

    def _refresh(self, message, tool_name):
        text = message["content"]
        if message["role"] == "tool" and self.expired and self.expired(json.loads(text)):
            return {**message, "content": json.dumps(
                {"expired": True, "note": "这份资料后来改过，内容不再提供，请重新查找"}, ensure_ascii=False)}
        if message["role"] != "tool" or len(text) <= self.long_result or tool_name in self.keep:
            return message
        key = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
        self.archive[key] = text
        note = {"preview": text[:self.preview], "cut": True, "total_chars": len(text), "archive_key": key}
        return {**message, "content": json.dumps(note, ensure_ascii=False)}

    def read_archive(self, key):
        """登记成工具，模型需要细节时按 key 取回原文。"""
        if key not in self.archive:
            raise Refused("没有这个编号")
        return self.archive[key]

    def build(self, messages):
        """返回这一次要发出去的消息，不改动 messages。"""
        names = {c["id"]: c["function"]["name"] for m in messages for c in m.get("tool_calls") or []}
        head = [m for m in messages if m["role"] == "system"]
        rounds = []                            # 一个用户问题加后面所有往来算一轮，整轮保留或整轮去掉
        for m in messages:
            if m["role"] == "user":
                rounds.append([m])
            elif m["role"] != "system" and rounds:
                rounds[-1].append(m)
        old = [[self._refresh(m, names.get(m.get("tool_call_id"))) for m in r] for r in rounds[:-1]]
        now = rounds[-1] if rounds else []
        rule = []
        if self.state:                         # 会变的内容放在稳定的 system 后面
            rule = [{"role": "system", "content": "现在有效的要求（以这里为准）："
                     + json.dumps(self.state, ensure_ascii=False)}]
        dropped = 0
        while estimate(head + sum(old, []) + rule + now) > self.room and old:
            old.pop(0)                         # 先去掉最早的一整轮，工具请求和结果不会被拆开
            dropped += 1
        view = head + sum(old, []) + rule + now
        size = estimate(view)
        if size > self.room:
            raise TooLong(f"光是本轮和要求就要约 {size}，只放得下 {self.room}")
        self.report = {"estimate": size, "room": self.room, "dropped_rounds": dropped, "messages": len(view)}
        return view
