"""模型入口：一个真的，一个假的，用法一样，可以互相替换。"""
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

NAMES = ("AGENT_BASE_URL", "AGENT_API_KEY", "AGENT_MODEL")


class ModelError(Exception):
    """给人看的错误，写清该改哪里。里面绝不带密钥。"""


def load_config(folder=None):
    """先看系统环境变量，再看 .env。"""
    folder = Path(folder or Path(__file__).parent)
    values, env = {}, folder / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            key, sep, value = line.partition("=")
            if sep and not line.lstrip().startswith("#"):
                values[key.strip()] = value.strip().strip("\"'")
    config = {n: os.environ.get(n) or values.get(n, "") for n in NAMES}
    empty = [n for n in NAMES if not config[n] or "在这里填" in config[n]]
    if empty:
        hint = "（发现了 .env.txt，请把名字改成 .env）" if (folder / ".env.txt").exists() else ""
        raise ModelError(f"还没填好：{'、'.join(empty)}。把 .env.example 复制成 .env，在里面填上{hint}")
    return config


class RealModel:
    """兼容 OpenAI 格式的接口，DeepSeek 可以直接用。"""

    def __init__(self, config=None, timeout=90):
        c = config or load_config()
        self.url = c["AGENT_BASE_URL"].rstrip("/") + "/chat/completions"
        self._key, self.name, self.timeout, self.usage = c["AGENT_API_KEY"], c["AGENT_MODEL"], timeout, []

    def __call__(self, messages, specs):
        body = {"model": self.name, "messages": messages}
        if specs:
            body["tools"] = specs
        request = urllib.request.Request(
            self.url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {self._key}"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise ModelError(explain(e.code)) from None
        except json.JSONDecodeError:
            raise ModelError("返回的不是接口数据。地址可能填成了网页，看看 AGENT_BASE_URL") from None
        except OSError as e:
            raise ModelError(f"没连上模型服务（{type(e).__name__}）。看看网络和地址") from None
        self.usage.append(data.get("usage") or {})
        try:
            return data["choices"][0]["message"]
        except (KeyError, IndexError, TypeError):
            raise ModelError("返回里没有回答，这个服务的格式可能不一样") from None


def explain(code):
    return {
        400: "400：请求内容有问题。常见原因是模型不支持工具，或历史消息少了字段",
        401: "401：密钥不对，或者密钥和地址不是同一家的",
        402: "402：账户余额不够",
        404: "404：地址或模型名不对。AGENT_BASE_URL 后面不要再写 /chat/completions",
        429: "429：请求太密了，等一会儿再试",
    }.get(code, f"{code}：模型服务出错，稍后再试")


class FakeModel:
    """照剧本回答。剧本里的一项可以是文字、[(工具名, 参数), …]，或者一个看着消息现算的函数。"""

    def __init__(self, script):
        self.script, self.n, self.seen = list(script), 0, []

    def __call__(self, messages, specs):
        self.seen.append(json.loads(json.dumps(messages, ensure_ascii=False)))
        step = self.script[self.n]
        self.n += 1
        if callable(step):
            step = step(messages)
        if isinstance(step, str):
            return {"role": "assistant", "content": step}
        calls = [{"id": f"call_{self.n}_{i}", "type": "function", "function": {
            "name": name, "arguments": args if isinstance(args, str) else json.dumps(args, ensure_ascii=False)}}
            for i, (name, args) in enumerate(step)]
        return {"role": "assistant", "content": "", "tool_calls": calls}


def last_result(messages):
    """假模型用：取出最近一条工具结果。"""
    return json.loads(messages[-1]["content"])
