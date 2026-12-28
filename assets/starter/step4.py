"""第四关：放心让它改文件。你中途手改的内容，不会被它盖掉。
运行：python -X utf8 step4.py          （假模型）
　　　python -X utf8 step4.py --real   （真模型）"""
import sys
from pathlib import Path

from files import Workspace, add_file_tools
from loop import run_agent
from model import FakeModel, ModelError, RealModel, last_result
from registry import Registry

START = "# 读书会准备\n\n- [ ] 借活动室钥匙\n"
YOUR_EDIT = "- [ ] 我自己加的：带一个插线板\n"
NEW_LINE = "- [ ] 买茶包、饼干、便签本\n"


class BusyWorkspace(Workspace):
    """演示用：助手第一次读完 plan.md，你就手动改了它一次。"""
    edited = False

    def read(self, name):
        got = super().read(name)
        if name == "plan.md" and not self.edited:
            self.edited = True
            (self.root / name).write_bytes((got["text"] + YOUR_EDIT).encode("utf-8"))
            print("　　　　（这时你手动给 plan.md 加了一行）")
        return got


def main():
    folder = Path(__file__).parent / "work"
    folder.mkdir(exist_ok=True)
    (folder / "plan.md").write_bytes(START.encode("utf-8"))
    ws, reg = BusyWorkspace(folder), Registry()
    add_file_tools(reg, ws)

    def add_line(messages):
        got = last_result(messages)["data"]
        return [("save_file", {"name": "plan.md", "text": got["text"] + NEW_LINE, "version": got["version"]})]

    model = RealModel() if "--real" in sys.argv else FakeModel([
        [("read_file", {"name": "plan.md"})], add_line,            # 拿着旧版本去保存，会被挡
        [("read_file", {"name": "plan.md"})], add_line,            # 重新读，合并，再保存
        "已经加上采购这一项，你手动加的那行也在。"])
    messages = [{"role": "system", "content": "你帮忙维护 plan.md。改之前先读，保留已有的每一行。"},
                {"role": "user", "content": "在 plan.md 里加一项：买茶包、饼干、便签本。"}]
    result = run_agent(messages, model, reg.run, reg.specs())
    print("\n回答：", result["answer"] or "到次数上限停下了，没有做完")
    final = (folder / "plan.md").read_text(encoding="utf-8")
    print("\n文件现在是：\n" + final)
    # 不听它说做完了，自己看文件
    print("检查：你加的那行还在吗？", "在" if YOUR_EDIT.strip() in final else "不在了！")


if __name__ == "__main__":
    try:
        main()
    except ModelError as e:
        sys.exit(f"没跑成：{e}")
