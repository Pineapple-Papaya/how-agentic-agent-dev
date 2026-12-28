import json
from pathlib import Path

文件夹 = Path("work").resolve()
现在的版本 = "v2"

def 保存(原始参数):
    try:
        参数 = json.loads(原始参数)
    except json.JSONDecodeError:
        return "第一关没过：不是合法的 JSON"
    if set(参数) != {"文件", "正文", "版本"}:  # ① 格式对不对
        return "第一关没过：要有 文件、正文、版本 三项"
    if not (文件夹 / 参数["文件"]).resolve().is_relative_to(文件夹):  # ② 去的地方对不对
        return "第二关没过：只能写工作文件夹里的文件"
    if 参数["版本"] != 现在的版本:  # ③ 拿的是不是最新的
        return f"第三关没过：你读的是 {参数['版本']}，现在是 {现在的版本}"
    return "三关都过了，可以动手"  # ④ 都过了才执行

print(保存('{"文件": "a.md"}'))
print(保存('{"文件": "../别人的/b.md", "正文": "x", "版本": "v2"}'))
print(保存('{"文件": "a.md", "正文": "x", "版本": "v1"}'))
print(保存('{"文件": "a.md", "正文": "x", "版本": "v2"}'))
