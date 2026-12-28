"""跨会话的记忆。用户点头才写进去；修改和撤回都是加一行，从不删旧行。"""
import sqlite3
from datetime import datetime, timezone

from registry import Refused


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class Memory:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS facts(
            revision INTEGER PRIMARY KEY AUTOINCREMENT, scope TEXT, key TEXT, value TEXT,
            quote TEXT, valid_from TEXT, written_at TEXT)""")
        self.db.commit()
        self.pending = {}

    def propose(self, key, value, quote, scope="全部"):
        """模型只能提议。quote 留原话，「打算」不能记成「已经」。"""
        pid = f"p{len(self.pending) + 1}"
        self.pending[pid] = {"scope": scope, "key": key, "value": value, "quote": quote}
        return {"proposal": pid, "status": "等用户确认，还没有保存"}

    def confirm(self, pid, valid_from=None):
        """只由程序在用户点头之后调用，不登记成模型的工具。"""
        p = self.pending.pop(pid)
        return self._write(p["scope"], p["key"], p["value"], p["quote"], valid_from)

    def reject(self, pid):
        self.pending.pop(pid)

    def retract(self, key, quote, scope="全部"):
        """撤回也加一行。要是把最新一行删掉，更旧的值会重新生效。"""
        return self._write(scope, key, None, quote, None)

    def _write(self, scope, key, value, quote, valid_from):
        stamp = now()
        cur = self.db.execute(
            "INSERT INTO facts(scope,key,value,quote,valid_from,written_at) VALUES(?,?,?,?,?,?)",
            (scope, key, value, quote, valid_from or stamp, stamp))
        self.db.commit()
        return cur.lastrowid

    def revise(self, key, value, quote, seen_revision, scope="全部", valid_from=None):
        """拿着旧修订号来改，说明中间有人改过，先重新读。"""
        row = self.current(scope).get(key)
        if (row or {}).get("revision") != seen_revision:
            raise Refused("这条记忆已经变了，请重新读取再确认")
        return self._write(scope, key, value, quote, valid_from)

    def current(self, scope="全部", at=None):
        """某一时刻有效的要求。按生效时间挑，不按写入先后，补录旧事才不会盖掉新要求。"""
        rows = self.db.execute(
            "SELECT scope,revision,key,value,quote,valid_from FROM facts WHERE scope IN (?, '全部') "
            "AND valid_from<=? ORDER BY valid_from, revision", (scope, at or now())).fetchall()
        # 撤回以前写下的都作废，约好以后才生效的也算在内，免得到了那天又冒出来
        cut = {}
        for s, revision, key, value, *_ in rows:
            if value is None:
                cut[s, key] = max(revision, cut.get((s, key), 0))
        latest = {}
        for s, revision, key, value, quote, valid_from in rows:
            if revision >= cut.get((s, key), 0):
                latest[s, key] = {"revision": revision, "value": value, "quote": quote, "valid_from": valid_from}
        # 先放一直有效的，再用这个范围里的盖上去
        return {key: v for part in ("全部", scope) for (s, key), v in latest.items()
                if s == part and v["value"] is not None}
