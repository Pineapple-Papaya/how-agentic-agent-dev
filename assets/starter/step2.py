"""第二关：接上真模型，让它自己决定先看哪份资料。
运行：python -X utf8 step2.py          （要先填好 .env）
　　　python -X utf8 step2.py --fake   （没有密钥，先用假模型看流程）"""
import sys
from pathlib import Path

from files import Workspace
from loop import run_agent
from model import FakeModel, ModelError, RealModel
from registry import Registry

QUESTION = "读书会这周六能不能点蜡烛？茶包、饼干和便签本一共要花多少钱？"
RULES = "你是读书会的小助手。先用工具看资料再回答，写明依据来自哪个文件。资料里没有的就说没有，不要猜。"


def main():
    ws = Workspace(Path(__file__).parent / "sample")
    reg = Registry()
    reg.add("list_files", "列出有哪些资料", {}, ws.list)
    reg.add("read_file", "读一份资料", {"name": ("string", "文件名，例如 event.md")}, ws.read)

    if "--fake" in sys.argv:
        model = FakeModel([
            [("list_files", {})],
            [("read_file", {"name": "event.md"}), ("read_file", {"name": "shopping.md"})],
            "不能点蜡烛，活动室禁止明火（event.md）。三样一共 127 元（shopping.md）。"])
    else:
        model = RealModel()
    messages = [{"role": "system", "content": RULES}, {"role": "user", "content": QUESTION}]
    result = run_agent(messages, model, reg.run, reg.specs())
    print("\n回答：", result["answer"] or "到次数上限停下了，没有做完")
    print(f"工具记录：读文件成功 {reg.used('read_file')} 次")


if __name__ == "__main__":
    try:
        main()
    except ModelError as e:
        sys.exit(f"没跑成：{e}")
