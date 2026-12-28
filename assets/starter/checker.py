"""独立检查：不听模型说做好了，自己看结果。也用来比较新旧两版。"""


def run_cases(check, cases):
    """check(plan, task) 返回 True 或 False。cases 里每项写 name、plan、task、valid。"""
    report = {"false_reject": [], "missed": [], "crashed": []}
    for c in cases:
        data = {"name": c["name"], "plan": c["plan"], "task": c["task"], "expected": c["valid"]}
        try:
            got = check(c["plan"], c["task"])
        except Exception as e:
            # 没跑起来要单独数。不然误拒绝和漏检都是 0，看着像全对
            report["crashed"].append({**data, "error": f"{type(e).__name__}: {e}"})
            continue
        if got is not True and c["valid"]:
            report["false_reject"].append(data)
        elif got is True and not c["valid"]:
            report["missed"].append(data)
    report["total"] = len(cases)
    report["passed"] = bool(cases) and not (report["false_reject"] or report["missed"] or report["crashed"])
    return report


def feedback(report):
    """退回给模型看的话。一定附上判错的那份数据，只说「错了」它找不到该改哪。"""
    if report["passed"]:
        return "全部通过"
    lines = []
    for kind, title in (("crashed", "没跑起来"), ("false_reject", "合格的被拒绝"), ("missed", "不合格的被放过")):
        for item in report[kind][:5]:
            lines.append(f"{title}：{item}")
    return "\n".join(lines)


def compare(old_runs, new_runs, least=5):
    """每一遍记成 {"task": 名字, "ok": 真假, "tokens": 数}，可以再加 "blocked": 被程序拦下几次。
    两版要做同一批任务。"""
    def count(runs):
        table = {}
        for r in runs:
            table.setdefault(r["task"], []).append(r)
        return table
    old, new = count(old_runs), count(new_runs)
    if set(old) != set(new):
        return {"verdict": "不能比：两版做的任务不一样"}
    if not old or min(len(v) for v in [*old.values(), *new.values()]) < least:
        return {"verdict": f"不能比：每种任务至少各跑 {least} 遍"}

    def summary(table):
        runs = [r for v in table.values() for r in v]
        return {"ok": sum(r["ok"] for r in runs), "runs": len(runs),
                "tokens": round(sum(r["tokens"] for r in runs) / len(runs)),
                "blocked": round(sum(r.get("blocked", 0) for r in runs) / len(runs), 2)}
    worse = [t for t in old if sum(r["ok"] for r in new[t]) < sum(r["ok"] for r in old[t])]
    a, b = summary(old), summary(new)
    if worse:
        verdict = f"先别换：{'、'.join(worse)} 变差了"
    elif b["blocked"] > a["blocked"]:
        # 分数一样甚至满分，被拦的却多了，多半是学会了「先试试看，拦下再说」
        verdict = "先别换：被程序拦下的次数变多了，看看它走了哪条路"
    elif b["ok"] / b["runs"] - a["ok"] / a["runs"] >= 0.2:
        verdict = "新版明显更好，可以换；旧版留着，随时退回"
    else:
        verdict = "看不出差别，先不换"
    return {"old": a, "new": b, "verdict": verdict}
