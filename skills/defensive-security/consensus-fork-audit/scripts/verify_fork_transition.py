#!/usr/bin/env python3
"""Verify a fork transition on a running node by polling its REST API.

Waits until the chain reaches --fork, then compares windows before/after the fork:
block size cap, per-tx gas cap, base fee presence, COM/finality flags.

Usage:
  python3 verify_fork_transition.py --api http://127.0.0.1:8679 --fork 25891380 \
      --max-tx-gas 16777216 --max-block-size 8388608 \
      --out findings/FORK-VERIFY.md --state recon/fork_state.json

Exit codes: 0 = all good, 2 = violations found, 1 = API unreachable.
"""
import argparse
import json
import time
import urllib.request
from datetime import datetime, timezone


def get(api, path, timeout=20):
    with urllib.request.urlopen(f"{api}{path}", timeout=timeout) as r:
        return json.loads(r.read())


def snapshot(api, n, max_tx_gas, max_block_size):
    b = get(api, f"/blocks/{n}")
    txs = b.get("transactions") or []
    over = [t.get("gas") for t in txs if isinstance(t.get("gas"), int) and t["gas"] > max_tx_gas]
    size = b.get("size")
    return {
        "number": b.get("number"),
        "baseFeePerGas": b.get("baseFeePerGas", b.get("baseFee")),
        "com": b.get("com"),
        "finalized": b.get("isFinalized"),
        "size": size,
        "size_ok": (size is None) or (size <= max_block_size),
        "tx_count": len(txs),
        "tx_gas_over_max": over,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://127.0.0.1:8679")
    ap.add_argument("--fork", type=int, required=True)
    ap.add_argument("--max-tx-gas", type=int, default=0)
    ap.add_argument("--max-block-size", type=int, default=0)
    ap.add_argument("--out", default="FORK-VERIFY.md")
    ap.add_argument("--state", default="fork_state.json")
    ap.add_argument("--poll", type=int, default=30)
    ap.add_argument("--wait-post", type=int, default=3, help="extra blocks to wait after fork")
    a = ap.parse_args()

    while True:
        try:
            best = get(a.api, "/blocks/best")["number"]
        except Exception as e:  # noqa: BLE001
            print(f"[verify] api error: {e}", flush=True)
            time.sleep(a.poll)
            continue
        print(f"[verify] best={best:,} remaining={a.fork - best:,}", flush=True)
        if best >= a.fork + a.wait_post:
            break
        time.sleep(a.poll)

    pre = [snapshot(a.api, a.fork - i, a.max_tx_gas, a.max_block_size) for i in (1, 2, 3)]
    post = [snapshot(a.api, a.fork + i, a.max_tx_gas, a.max_block_size)
            for i in range(a.wait_post + 1)]

    header = ["| block | baseFee | com | finalized | size | size ok | tx | gas over cap |",
              "|---|---|---|---|---|---|---|---|"]

    def row(r):
        return (f"| {r['number']:,} | {r['baseFeePerGas']} | {r['com']} | {r['finalized']} | "
                f"{r['size']} | {'yes' if r['size_ok'] else 'NO'} | {r['tx_count']} | "
                f"{r['tx_gas_over_max'] or '-'} |")

    violations = []
    for r in post:
        if not r["size_ok"]:
            violations.append(f"block {r['number']} size {r['size']} > {a.max_block_size}")
        if r["tx_gas_over_max"]:
            violations.append(f"block {r['number']} tx gas {r['tx_gas_over_max']} > {a.max_tx_gas}")
        if r["baseFeePerGas"] in (None, "", "0x0"):
            violations.append(f"block {r['number']} missing base fee")
        if r["com"] is False or r["finalized"] is False:
            violations.append(f"block {r['number']} com/finality inactive")

    lines = [f"# Fork verification — block {a.fork:,}", "",
             f"Checked: {datetime.now(timezone.utc).isoformat(timespec='seconds')}", "",
             "## Before fork", ""] + header + [row(r) for r in pre] + \
            ["", "## After fork", ""] + header + [row(r) for r in post] + ["", "## Verdict", ""]
    lines += (["**VIOLATIONS FOUND:**"] + [f"- {v}" for v in violations]) if violations else [
        "- Block size cap, per-tx gas cap, base fee and finality all hold across the fork.",
        "- Fork transition accepted and validated on the replayed chain."]

    with open(a.out, "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(a.state, "w") as f:
        json.dump({"fork": a.fork, "violations": violations, "pre": pre, "post": post}, f, indent=2)
    print(f"[verify] done. violations={len(violations)} -> {a.out}", flush=True)
    return 0 if not violations else 2


if __name__ == "__main__":
    raise SystemExit(main())
