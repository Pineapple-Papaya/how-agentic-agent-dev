"""资料问答助手的五件事：有出处、说清查过哪里、记和撤回、资料改了会失效、失败说得清。"""
import json
import tempfile
import unittest
from pathlib import Path

from files import MISSING, Workspace
from helper import Helper
from model import FakeModel, last_result


def read_first(messages):
    hit = last_result(messages)["data"]["hits"][0]
    return [("read_source", {k: hit[k] for k in ("name", "start", "end", "version")})]


def find(words):
    return [("search", {"query": words, "only": ""})]


class HelperTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.ws = Workspace(self.dir / "notes")
        self.ws.save("缓存.md", "缓存按块命中，每块 64 个 token。", MISSING)
        self.open = []

    def tearDown(self):
        for h in self.open:
            h.memory.db.close()
        self.tmp.cleanup()

    def start(self, script, answer="y"):
        self.open.append(Helper(self.dir / "notes", self.dir / "h.db", FakeModel(script),
                                ask=lambda _: answer, log=lambda _: None))
        return self.open[-1]

    def results(self, helper):
        return [json.loads(m["content"]) for m in helper.messages if m["role"] == "tool"]

    def test_读回原文并知道出处(self):
        h = self.start([find("缓存每块"), read_first, "64，见 缓存.md"])
        h.say("一块多少？")
        self.assertEqual(self.results(h)[1]["data"]["name"], "缓存.md")
        self.assertIn("64", self.results(h)[1]["data"]["text"])

    def test_图片不会让查找出错(self):
        (self.dir / "notes" / "图.png").write_bytes(b"\x89PNG\xff")
        h = self.start([find("缓存"), "好"])
        h.say("缓存")
        self.assertTrue(self.results(h)[0]["ok"])

    def test_没查到时说清查过哪里(self):
        h = self.start([find("学费"), "没查到"])
        h.say("学费多少？")
        self.assertEqual(self.results(h)[0]["data"]["searched_files"], ["缓存.md"])

    def test_点头才记_新会话还在_可以撤回(self):
        offer = [("propose_memory", {"key": "长度", "value": "三句话", "quote": "以后短一点"})]
        self.start([offer, "好"], answer="n").say("以后短一点")
        self.assertEqual(self.start([]).memory.current(), {})
        self.start([offer, "好"]).say("以后短一点")
        h = self.start(["一", "二"])
        h.say("你好")
        self.assertIn("三句话", str(h.model.seen[0]))
        h.memory.retract("长度", "不用了")
        h.say("再问")
        self.assertNotIn("三句话", str(h.model.seen[1]))

    def test_资料改了_旧依据不再给模型看(self):
        h = self.start([find("缓存每块"), read_first, "好", "好"])
        h.say("一块多少？")
        self.ws.save("缓存.md", "缓存按块命中，每块 128 个 token。", self.ws.read("缓存.md")["version"])
        h.say("再说一遍")
        self.assertNotIn("64", str(h.model.seen[-1]))
        self.assertIn("expired", str(h.model.seen[-1]))
        self.assertIn("64", str(h.messages))

    def test_失败分得清_下一个问题重新算次数(self):
        h = self.start([[("search", {"q": 1})], find("缓存"), "一", find("缓存"), "二"])
        h.reg.max_calls = 2
        real = h.reg.tools["search"]["func"]

        def broken(**_):
            raise ConnectionError
        h.reg.tools["search"]["func"] = broken
        h.say("?")
        self.assertEqual([r["kind"] for r in self.results(h)], ["bad_args", "failed"])
        h.reg.tools["search"]["func"] = real
        h.say("?")
        self.assertTrue(self.results(h)[2]["ok"])
        h.reg.run("search", "{}")
        self.assertEqual(h.reg.run("search", "{}")["kind"], "budget")
