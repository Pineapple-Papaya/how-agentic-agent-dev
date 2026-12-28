import sqlite3
库 = sqlite3.connect(":memory:")  # 换成文件名，关掉程序也还在
库.execute("CREATE TABLE 记忆(编号 INTEGER PRIMARY KEY, 什么, 值, 原话, 生效)")

def 写(什么, 值, 原话, 生效):
    库.execute("INSERT INTO 记忆(什么,值,原话,生效) VALUES(?,?,?,?)", (什么, 值, 原话, 生效))

def 现在(什么):  # 按生效时间挑最新的
    行 = 库.execute("SELECT 值 FROM 记忆 WHERE 什么=? ORDER BY 生效 DESC, 编号 DESC", (什么,)).fetchone()
    return 行[0] if 行 else None

提议 = ("预算", "200", "这次就按 200 吧", "06-01")  # ① 模型只能提议，附上原话
用户点头 = True  # ② 问过用户，得到明确的同意
if 用户点头:
    写(*提议)  # ③ 程序写进去
print("第一次：", 现在("预算"))
写("预算", "260", "涨到 260", "06-10")  # ④ 修改：加一行，不改旧行
写("预算", "150", "补一句，六月五号那次是 150", "06-05")  # 补录旧事，不会盖掉新的
print("修改以后：", 现在("预算"))
写("预算", None, "不限预算了", "06-12")  # ⑤ 撤回：也是加一行
print("撤回以后：", 现在("预算"), "，一共留着", 库.execute("SELECT count(*) FROM 记忆").fetchone()[0], "行")
