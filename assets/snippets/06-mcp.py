import json, subprocess, sys

服务 = r"""
import json, sys
说明 = [{"name": "add", "description": "两个数相加"}]
for 行 in sys.stdin:  # 服务端：收一行，回一行
    问 = json.loads(行)
    if 问["method"] == "tools/list":
        答 = {"tools": 说明}
    else:
        数 = 问["params"]["arguments"]
        答 = {"content": [{"type": "text", "text": str(数["a"] + 数["b"])}]}
    print(json.dumps({"jsonrpc": "2.0", "id": 问["id"], "result": 答}), flush=True)
"""
对方 = subprocess.Popen([sys.executable, "-X", "utf8", "-c", 服务], text=True,  # ① 启动服务
                      encoding="utf-8", stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def 问(编号, 方法, 参数):
    对方.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 编号, "method": 方法, "params": 参数}) + "\n")
    对方.stdin.flush()
    return json.loads(对方.stdout.readline())["result"]

print("它会：", 问(1, "tools/list", {})["tools"])  # ② 问它会什么
结果 = 问(2, "tools/call", {"name": "add", "arguments": {"a": 28, "b": 45}})  # ③ 请它做一次
print("算出来：", 结果["content"][0]["text"])  # ④ 结果拿回来
对方.stdin.close(); 对方.wait()
