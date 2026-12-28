import json, pathlib, tempfile
存档 = pathlib.Path(tempfile.mkdtemp()) / "进度.json"
外面的订单 = []  # 代表别人的系统，不归你管
def 读档():
    return json.loads(存档.read_text("utf-8")) if 存档.exists() else {"做完": [], "正在做": "", "用掉": 0}
def 写档(进度):
    存档.write_text(json.dumps(进度, ensure_ascii=False), "utf-8")

def 运行(断在=""):
    进度 = 读档()  # ① 开工先读进度，次数接着算
    for 步 in ("查场地", "订水", "发通知"):
        if 步 in 进度["做完"]:  # ② 做完的跳过
            continue
        if 进度["正在做"] == 步 and 步 in 外面的订单:  # ③ 上次断在半路：先去对方那里查
            print("  ", 步, "上次其实已经办成，不重复办")
        else:
            进度.update(正在做=步, 用掉=进度["用掉"] + 1)
            写档(进度)  # ④ 动手前先记下「正在做」和次数
            外面的订单.append(步)
            print("  ", 步, "办到一半，程序断了" if 步 == 断在 else "办好了")
            if 步 == 断在: return
        进度["做完"].append(步); 写档(进度)  # ⑤ 做完一步存一步

print("第一次："); 运行(断在="订水"); print("重新开始："); 运行()
print("外面一共收到：", 外面的订单, "，用掉", 读档()["用掉"], "次")
