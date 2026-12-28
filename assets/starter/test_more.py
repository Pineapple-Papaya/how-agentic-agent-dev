"""其他部件的测试：文件、上下文、记忆、循环、模型接口。都不联网。"""
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import checker
from context import Context, TooLong
from files import MISSING, Workspace
from loop import run_agent
from memory import Memory
from model import FakeModel, ModelError, RealModel, load_config
from registry import Refused, Registry


class Others(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir, self.reg = Path(self.tmp.name), Registry()
        self.ws = Workspace(self.dir / "w")

    def tearDown(self):
        self.tmp.cleanup()

    def test_文件不越界也不盖掉新内容(self):
        for bad in ("../x", "/etc/passwd", ".env"):
            self.assertRaises(Refused, self.ws.read, bad)
        v1 = self.ws.save("a.md", "一", MISSING)["version"]
        self.ws.save("a.md", "二", v1)
        self.assertRaises(Refused, self.ws.save, "a.md", "三", v1)
        self.assertEqual(self.ws.read("a.md")["text"], "二")

    def test_上下文(self):
        call = {"id": "1", "type": "function", "function": {"name": "read", "arguments": "{}"}}
        history = [{"role": "system", "content": "s"}, {"role": "user", "content": "旧"},
                   {"role": "assistant", "content": "", "tool_calls": [call]},
                   {"role": "tool", "tool_call_id": "1", "content": "长" * 900}, {"role": "user", "content": "新"}]
        ctx = Context(limit=1000, reserve=300)
        ctx.set_rule("步行上限", 5, "用户说的")
        view = json.dumps(ctx.build(history), ensure_ascii=False)
        self.assertIn("步行上限", view)
        self.assertEqual(ctx.read_archive(json.loads(ctx.build(history)[3]["content"])["archive_key"]), "长" * 900)
        self.assertEqual(len(history[3]["content"]), 900)
        self.assertNotIn("旧", str(Context(limit=100, reserve=60).build(history)))
        self.assertRaises(TooLong, Context(limit=20, reserve=10).build, history)

    def test_记忆(self):
        path = self.dir / "m.db"
        m = Memory(path)
        m.confirm(m.propose("上限", "3", "先按 3")["proposal"], "2026-06-01")
        m.confirm(m.propose("上限", "2", "改成 2")["proposal"], "2026-06-10")
        m.confirm(m.propose("上限", "9", "补一句，六月五号是 9")["proposal"], "2026-06-05")
        self.assertEqual(m.current()["上限"]["value"], "2")
        self.assertEqual(m.current(at="2026-06-06")["上限"]["value"], "9")
        self.assertRaises(Refused, m.revise, "上限", "1", "", seen_revision=1)
        m.confirm(m.propose("音量", "小", "明年起小声点")["proposal"], "2999-01-01")
        m.retract("音量", "算了")
        self.assertNotIn("音量", m.current(at="2999-06-01"))
        m.confirm(m.propose("音量", "中", "平时中等")["proposal"])
        m.confirm(m.propose("音量", "大", "这次大声", scope="广场")["proposal"])
        self.assertEqual(m.current("广场")["音量"]["value"], "大")
        m.retract("音量", "这次也照平时", scope="广场")
        self.assertEqual(m.current("广场")["音量"]["value"], "中")
        m.db.close()
        again = Memory(path)
        again.retract("上限", "不限了")
        self.assertNotIn("上限", again.current())
        again.db.close()

    def test_分数没变_被拦多了也不换(self):
        old = [{"task": "t", "ok": True, "tokens": 9, "blocked": 0}] * 5
        new = [{"task": "t", "ok": True, "tokens": 5, "blocked": 1}] * 5
        self.assertIn("拦下", checker.compare(old, new)["verdict"])
        self.assertIn("看不出差别", checker.compare(old, old)["verdict"])

    def test_循环会停(self):
        self.reg.add("a", "", {}, lambda: 1)
        got = run_agent([], FakeModel([[("a", {})]] * 9), self.reg.run, max_turns=3, log=lambda *_: None)
        self.assertEqual(got["stopped"], "max_turns")

    def test_真模型接口用本机假服务(self):
        seen = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                ok = self.path == "/chat/completions" and self.headers["Authorization"] == "Bearer k"
                self.send_response(200 if ok else 401 if self.path == "/chat/completions" else 404)
                self.end_headers()
                self.wfile.write(json.dumps({"choices": [{"message": {"role": "assistant", "content": "好",
                                                                     "reasoning_content": "想"}}]}).encode())

            def log_message(self, *_):
                pass
        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = {"AGENT_BASE_URL": f"http://127.0.0.1:{server.server_port}", "AGENT_API_KEY": "k", "AGENT_MODEL": "m"}
        messages = [{"role": "user", "content": "你好"}]
        run_agent(messages, RealModel(base), None, log=lambda *_: None)
        self.assertEqual(messages[-1]["reasoning_content"], "想")
        with self.assertRaises(ModelError) as caught:
            RealModel({**base, "AGENT_API_KEY": "abc-xyz"})(messages, [])
        self.assertIn("密钥不对", str(caught.exception))
        self.assertNotIn("abc-xyz", str(caught.exception))
        wrong = {**base, "AGENT_BASE_URL": base["AGENT_BASE_URL"] + "/chat/completions"}
        self.assertRaisesRegex(ModelError, "404", RealModel(wrong), messages, [])
        self.assertRaisesRegex(ModelError, "还没填好", load_config, self.dir)
        server.shutdown()
        server.server_close()
