#!/usr/bin/env python3
"""token_probe.py — catat usage (hit/miss/CoT) per label."""
import hashlib
import json
import time
from pathlib import Path


class Probe:
    def __init__(self, path="trace.jsonl", run_id=None):
        self.path = Path(path)
        self.run_id = run_id or str(int(time.time()))

    def log(self, *, label, model, hit=0, miss=0, out=0, reasoning=0, prefix=""):
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.time(), "run_id": self.run_id, "label": label, "model": model,
                                "prompt_cache_hit_tokens": hit, "prompt_cache_miss_tokens": miss,
                                "completion_tokens": out, "reasoning_tokens": reasoning,
                                "prompt_tokens": hit + miss,
                                "prefix_hash": hashlib.sha256(prefix.encode()).hexdigest()[:16] if prefix else None}) + "\n")

    def instrument(self, client, label_from=None):
        orig = client.chat.completions.create

        def wrapped(*a, **kw):
            label = label_from(kw) if label_from else kw.pop("_label", "chat")
            thinking = kw.get("extra_body", {}).get("thinking", {}).get("type", "enabled")
            resp = orig(*a, **kw)
            u = getattr(resp, "usage", None)
            if u:
                det = getattr(u, "completion_tokens_details", None)
                self.log(label=f"{label}|think:{thinking}", model=kw.get("model", "?"),
                         hit=getattr(u, "prompt_cache_hit_tokens", 0) or 0,
                         miss=getattr(u, "prompt_cache_miss_tokens", 0) or 0, out=u.completion_tokens,
                         reasoning=getattr(det, "reasoning_tokens", 0) if det else 0,
                         prefix=json.dumps(kw.get("messages", [])[:2])[:4000])
            return resp
        client.chat.completions.create = wrapped
        return client
