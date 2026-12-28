"""第三关：加一个自己的工具。
运行：python -X utf8 step3.py          （假模型，故意先填错一次参数）
　　　python -X utf8 step3.py --real   （真模型）"""
import sys
from pathlib import Path

from files import Workspace
from loop import run_agent
from model import FakeModel, ModelError, RealModel
from registry import Refused, Registry


# ① 写一个普通的函数
def line_total(price, count):
    if count < 0:
        raise Refused("数量不能是负数")   # 确定什么都没做时才用 Refused，原因会原样告诉模型
    return {"price": price, "count": count, "total": price * count}


def main():
    ws = Workspace(Path(__file__).parent / "sample")
    reg = Registry()
    reg.add("read_file", "读一份资料", {"name": ("string", "文件名，例如 shopping.md")}, ws.read)
    # ② 登记它，说明是写给模型看的：做什么、参数是什么、什么时候用
    reg.add("line_total", "算一种东西的小计：单价乘数量。算钱时用它，不要心算",
            {"price": ("number", "单价，单位元，只写数字"), "count": ("integer", "数量，只写整数")}, line_total)

    if "--real" in sys.argv:
        model = RealModel()
    else:
        model = FakeModel([
            [("read_file", {"name": "shopping.md"})],
            [("line_total", {"price": 15, "count": "三袋"})],        # 故意填错
            [("line_total", {"price": 15, "count": 3}), ("line_total", {"price": 6, "count": 9}),
             ("line_total", {"price": 28, "count": 1})],
            "一共 45 + 54 + 28 = 127 元，200 元的预算还剩 73 元。"])
    messages = [{"role": "system", "content": "你帮忙核对采购清单。先读资料，再用工具算钱。"},
                {"role": "user", "content": "shopping.md 里的东西一共多少钱？预算还剩多少？"}]
    result = run_agent(messages, model, reg.run, reg.specs())
    # ③ 填错的那次，程序告诉了模型哪里不对
    for m in messages:
        if m["role"] == "tool" and '"bad_args"' in m["content"]:
            print("\n被挡下的那次，模型收到的是：", m["content"])
    print("\n回答：", result["answer"] or "到次数上限停下了，没有做完")


if __name__ == "__main__":
    try:
        main()
    except ModelError as e:
        sys.exit(f"没跑成：{e}")
