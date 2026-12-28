"""行动循环。写好以后就不再动它，新能力都从 model、run_tool 两个入口接进来。"""
import json


def run_agent(messages, model, run_tool, specs=(), max_turns=8, log=print):
    """messages 会被直接追加，跑完后它就是完整记录。

    model(messages, specs) 返回一条 assistant 消息。
    run_tool(name, arguments) 返回一个能转成 JSON 的字典。
    """
    for turn in range(1, max_turns + 1):
        reply = model(messages, list(specs))
        # 整条放回去，一个字段都不删：有的服务要求把推理内容原样带回，少了会报 400
        messages.append(reply)
        calls = reply.get("tool_calls") or []
        if not calls:
            log(f"第 {turn} 轮：模型给出回答，结束")
            return {"answer": reply.get("content") or "", "stopped": "done", "turns": turn}
        for call in calls:
            name = call["function"]["name"]
            args = call["function"]["arguments"]
            result = run_tool(name, args)
            mark = "成功" if result.get("ok") else f"没成（{result.get('kind')}）"
            log(f"第 {turn} 轮：模型要用 {name} {args} → {mark}")
            # tool_call_id 让模型知道这份结果对应哪一次请求
            messages.append({"role": "tool", "tool_call_id": call["id"],
                             "content": json.dumps(result, ensure_ascii=False)})
        log(f"　　　　现在一共 {len(messages)} 条消息")
    # 停下来不等于做完，调用的人要能分得出来
    return {"answer": "", "stopped": "max_turns", "turns": max_turns}
