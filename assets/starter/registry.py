"""工具登记处：登记、检查参数、执行、记账。

失败分成几类报，因为模型的下一步不一样：
  bad_args  参数不对，改了参数再来
  refused   参数没问题，但条件不满足（版本旧了、路径越界），先重新读取
  failed    执行中出错，可能做成了也可能没有，先回读再决定
  budget    次数用完了，别再试
"""
import json

TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool}


class Refused(Exception):
    """工具主动拒绝。确定什么都没改时才抛它。"""


class Registry:
    def __init__(self, max_calls=20):
        self.tools, self.log, self.max_calls, self.mark = {}, [], max_calls, 0

    def add(self, name, description, params, func, limit=None):
        """params 写成 {"参数名": ("类型", "给模型看的说明")}；limit 是最多成功几次。"""
        self.tools[name] = {"description": description, "params": params,
                            "func": func, "limit": limit}

    def new_question(self):
        """用户问下一个问题时调用：次数重新算，记录全都留着。"""
        self.mark = len(self.log)

    def specs(self, only=None):
        """给模型看的工具说明。only 用来只开放一部分。"""
        out = []
        for name, t in self.tools.items():
            if only is not None and name not in only:
                continue
            props = {k: {"type": ty, "description": d} for k, (ty, d) in t["params"].items()}
            out.append({"type": "function", "function": {
                "name": name, "description": t["description"],
                "parameters": {"type": "object", "properties": props,
                               "required": list(props), "additionalProperties": False}}})
        return out

    def used(self, name):
        """这个问题里成功了几次。汇报时以这里为准，不以模型的说法为准。"""
        return sum(r["name"] == name and r["ok"] for r in self.log[self.mark:])

    def run(self, name, arguments, allowed=None):
        result = self._run(name, arguments, allowed)
        self.log.append({"name": name, "arguments": arguments, "ok": result["ok"],
                         "kind": result.get("kind")})
        return result

    def _run(self, name, arguments, allowed):
        if len(self.log) - self.mark >= self.max_calls:
            return fail("budget", "工具总次数用完了，请根据已有结果回答，并说明缺什么")
        tool = self.tools.get(name)
        # 没开放的工具，模型也可能去调，所以执行时要再查一次
        if tool is None or (allowed is not None and name not in allowed):
            return fail("bad_args", f"没有开放 {name} 这个工具")
        try:
            args = json.loads(arguments or "{}")
        except json.JSONDecodeError:
            return fail("bad_args", "参数不是合法的 JSON")
        problem = check_args(args, tool["params"])
        if problem:
            return fail("bad_args", problem)
        if tool["limit"] is not None and self.used(name) >= tool["limit"]:
            return fail("budget", f"{name} 最多成功 {tool['limit']} 次，已经用完")
        try:
            return {"ok": True, "data": tool["func"](**args)}
        except Refused as e:
            return fail("refused", str(e))
        except Exception as e:  # 网络断开也走这里，不能说成参数错
            return fail("failed", f"执行出错（{type(e).__name__}），不确定做成没有。会改东西的，先回读再决定；只是查询的，可以再试一次")


def fail(kind, message):
    return {"ok": False, "kind": kind, "error": message}


def check_args(args, params):
    """返回一句人话；没问题就返回 None。"""
    if not isinstance(args, dict):
        return "参数要写成一个对象"
    extra, missing = set(args) - set(params), set(params) - set(args)
    if extra or missing:
        return f"多了 {sorted(extra)}，少了 {sorted(missing)}"
    for key, (kind, _) in params.items():
        value = args[key]
        # Python 里 True 也算整数，要单独挡一下
        if not isinstance(value, TYPES[kind]) or (kind != "boolean" and isinstance(value, bool)):
            return f"{key} 应该是 {kind}，收到的是 {type(value).__name__}"
    return None
