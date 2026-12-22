# Cell patterns that survived real runs

## result.json (one per cell, always written)

```json
{
  "cell_id": "cell-ssrf-5464a2",
  "target": "http://host.docker.internal:9877",
  "vuln_class": "ssrf",
  "method": "oob_callback_http",
  "status": "confirmed",
  "severity": "high",
  "cvss": "8.6",
  "confidence": "confirmed",
  "endpoint": "http://target/?url=http://127.0.0.1:9888/hx5464a2-1794518938",
  "summary": "3 OOB callbacks with the injected marker prefix",
  "ports": "9560-9599",
  "worker": "llm",
  "finished_at": "2026-11-12T21:29:19Z"
}
```

`confidence`: `confirmed` = fired 3× and pasted, or an OOB callback arrived; `likely` = fired once or
environment-dependent; `unverified` = a scanner said so and nobody fired it. Never round up.

## OOB listener (host side, one per swarm)

- `ThreadingHTTPServer` on `0.0.0.0:<port>`; record every hit as one JSON line
  `{ts, prefix, path, method, ua, remote}` to `oob/hits.jsonl` under a lock.
- Control endpoints: `GET /__health` → `{"ok":true,"hits":N}`, `GET /__hits?prefix=hx…` → matching hits.
- Prefix is the attribution key; the cell embeds it in the payload path (`/<prefix>/probe`).
- Query hits from inside the container against `host.docker.internal:<port>`, and build the planted
  payload against an address the target itself can reach. Two env vars, never one.

## LLM worker flow (plan → execute → verdict)

1. **Plan**: send target/class/method/entrypoint/OOB address, require JSON
   `{"hypothesis": str, "probes": [{"path": str, "why": str}]}` — max 5 probes, GET/HEAD only.
2. **Execute** in the runner: sanitize path, enforce same host, run each probe 3× with a short delay,
   record `{status, len, sha[:16], marker_seen, oob_hits}`.
3. **Verdict**: send only the recorded evidence, require
   `{"verdict": "confirmed|likely|clean", "severity", "cvss", "summary"}`. Force `confirmed` when the
   OOB listener actually received the marker, regardless of what the model says.
4. Persist `poc/{request.txt,response.txt,evidence.json}` so a triager can replay without the model.

Retry policy for the API call: 5 attempts, `Retry-After` if present, else 4·2^n seconds, and log every
retry with the attempt number. Spawn staggering is set by the conductor, not the cell.

## Static module cell (repo review)

- Input: `CELL_REPO=/repo/<module>`, `PATTERN_SET=<lang>`, mounted read-only, `--network none`.
- Output: counts per rule + up to N leads for rules with weight ≥ 2.
- Report fields worth keeping: `files`, `lines`, `hits`, `by_rule` — they let you compare modules
  without pretending a grep hit is a finding.

## Registry (conductor-owned, atomic)

```json
{"run_id":"20261112-212521","max_cells":4,
 "cells":[{"cell_id":"cell-xss-c71e29","target":"…","vuln_class":"xss",
           "method":"reflected_marker_breakout","exit":0,"status":"clean",
           "confidence":"unverified","severity":"info","cvss":"0.0","leads":0,
           "port_block":"9240-9279"}],
 "totals":{"spawned":4,"clean":4,"failed":0},"quarantined":[]}
```

Write `registry.json.tmp` then `os.replace`. A rollup that reads a half-written registry is worse than
no rollup.
