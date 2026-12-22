#!/usr/bin/env python3
"""budget.py — guard konteks, prefix stabil, cache panggilan."""
import hashlib
import json
import time
from pathlib import Path

NO_THINK = {"thinking": {"type": "disabled"}}
LOW_EFFORT = {"thinking": {"type": "enabled"}, "reasoning_effort": "low"}


def estimate(messages) -> int:
    return max(1, len(json.dumps(messages)) // 4)


def strip_reasoning(messages):
    return [{k: v for k, v in m.items() if k != "reasoning_content"} for m in messages]


def truncate_middle(text: str, max_chars: int = 6000, mark="\n…[dipotong]…\n") -> str:
    if len(text) <= max_chars:
        return text
    h = max_chars // 2
    return text[:h] + mark + text[-h:]


def stable_system(system: str, volatile: str = "") -> list[dict]:
    msgs = [{"role": "system", "content": system}]
    if volatile:
        msgs.append({"role": "system", "content": volatile})
    return msgs


def stable_tools(tools: list[dict]) -> list[dict]:
    return sorted(tools, key=lambda t: t["function"]["name"])


class ContextBudget:
    def __init__(self, max_tokens=8000, keep_last=6, pinned=()):
        self.max_tokens, self.keep_last, self.pinned = max_tokens, keep_last, set(pinned)

    def fit(self, messages):
        if estimate(messages) <= self.max_tokens:
            return messages
        sysm = [m for m in messages if m.get("role") == "system"]
        rest = [m for m in messages if m.get("role") != "system"]
        cut = len(rest) - self.keep_last
        kept = [m for i, m in enumerate(rest) if i in self.pinned or i >= cut]
        if cut > 0:
            kept.insert(0, {"role": "system", "content": f"[{cut} pesan lama dibuang]"})
        return sysm + kept


class CallCache:
    def __init__(self, path="ds_cache.json", ttl=86400):
        self.path, self.ttl = Path(path), ttl
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {}

    def key(self, model, messages):
        return hashlib.sha256(json.dumps([model, messages], sort_keys=True).encode()).hexdigest()

    def get(self, k):
        e = self.data.get(k)
        return e["value"] if e and time.time() - e["ts"] < self.ttl else None

    def put(self, k, v):
        self.data[k] = {"ts": time.time(), "value": v}
        if len(self.data) > 5000:
            self.data = dict(sorted(self.data.items(), key=lambda kv: -kv[1]["ts"])[:4000])
        self.path.write_text(json.dumps(self.data))

    def call(self, fn, model, messages, **kw):
        k = self.key(model, messages)
        hit = self.get(k)
        if hit is not None:
            return hit
        out = fn(model=model, messages=messages, **kw)
        self.put(k, out)
        return out
