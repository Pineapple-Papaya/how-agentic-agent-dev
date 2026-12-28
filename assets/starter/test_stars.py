"""8 个最要紧的坑，程序这一侧挡没挡住。

★1 到 ★8 对应踩坑清单里最要紧的 8 条，编号一一对应。
测不了的：真模型会不会照着手册做、会不会把话说过头。这两件要接真模型，每种情况问 5 遍再看。
"""
import tempfile
import unittest
from pathlib import Path

import checker
from files import MISSING, Workspace
from registry import Registry
from search import Library


class Stars(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir, self.reg = Path(self.tmp.name), Registry()
        self.ws = Workspace(self.dir / "w")

    def tearDown(self):
        self.tmp.cleanup()

    def test_1_网络断开不说成参数错(self):
        def broken():
            raise ConnectionError("断网")
        self.reg.add("web", "", {}, broken)
        self.assertEqual(self.reg.run("web", "{}")["kind"], "failed")
        self.assertEqual(self.reg.run("web", '{"x":1}')["kind"], "bad_args")

    def test_2_次数以记录为准(self):
        self.reg.add("web", "", {}, lambda: 1, limit=2)
        for _ in range(4):
            self.reg.run("web", "{}")
        self.assertEqual((self.reg.used("web"), len(self.reg.log)), (2, 4))

    def test_3_同一句报错先回读(self):
        for really_saved in (True, False):
            name = f"{really_saved}.md"

            def flaky(text, name=name, really_saved=really_saved):
                if really_saved:
                    self.ws.save(name, text, MISSING)
                raise TimeoutError
            reg = Registry()
            reg.add("save", "", {"text": ("string", "")}, flaky)
            self.assertEqual(reg.run("save", '{"text":"a"}')["kind"], "failed")
            self.assertEqual(self.ws.read(name)["text"] == "a", really_saved)

    def test_4_要求送到了也要查结果(self):
        report = checker.run_cases(lambda plan, task: plan["米"] <= task["上限"], [
            {"name": "超了", "plan": {"米": 3662}, "task": {"上限": 3000}, "valid": False}])
        self.assertTrue(report["passed"])

    def test_5_没查到会说清查了哪里(self):
        self.ws.save("a.md", "大厅从一头走到另一头约 500 米", MISSING)
        got = Library(self.ws).search("步行距离")
        self.assertEqual((got["hits"], got["searched_files"]), ([], ["a.md"]))
        self.assertIn("换个说法", got["note"])

    def test_6_反馈里有判错的数据(self):
        case = {"name": "c1", "plan": {"n": 1}, "task": {"request": {"guests": 9}}, "valid": True}
        self.assertIn("'guests': 9", checker.feedback(checker.run_cases(lambda p, t: False, [case])))
        crashed = checker.run_cases(lambda p, t: 1 / 0, [case])
        self.assertEqual((len(crashed["crashed"]), crashed["passed"]), (1, False))

    def test_7_只跑一遍不给结论(self):
        def runs(n, ok=True):
            return [{"task": "t", "ok": ok, "tokens": 10}] * n
        self.assertIn("不能比", checker.compare(runs(1), runs(1))["verdict"])
        self.assertIn("先别换", checker.compare(runs(5), runs(5, False))["verdict"])

    def test_8_不许用的工具由程序挡(self):
        self.reg.add("preview", "", {}, lambda: 1)
        self.assertFalse(self.reg.run("preview", "{}", allowed=["read"])["ok"])
