硬盘 = {}

def 会断线的保存(文件名, 正文, 断在写之前):
    if 断在写之前:
        raise TimeoutError
    硬盘[文件名] = 正文
    raise TimeoutError  # 其实写进去了，但没来得及告诉你

def 稳妥地保存(文件名, 正文, 断在写之前):
    try:
        会断线的保存(文件名, 正文, 断在写之前)  # ① 动手
    except TimeoutError:  # ② 不知道成没成
        print("  报错：等太久了")
        if 硬盘.get(文件名) == 正文:  # ③ 先回读，看真实情况
            return "已经写进去了，不用再写"  # ④ 在，就收工
        硬盘[文件名] = 正文  # ⑤ 不在，再写一次
        return "没写进去，补写了一次"
    return "一次就成"

print("情况一：", 稳妥地保存("a.md", "买茶包", 断在写之前=False))
print("情况二：", 稳妥地保存("b.md", "买茶包", 断在写之前=True))
