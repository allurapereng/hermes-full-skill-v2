#!/usr/bin/env python3
"""daemon.py v1.0.0 — polling feed dengan backoff eksponensial + circuit breaker.
Pakai: python3 daemon.py --feed <url> --iterations 3 --base 1 --max-errors 2 --state state.json --out daemon.jsonl
Pasif pada mode contoh; batas tulis 0. Python 3.10+."""
import argparse, json, random, sys, time
import requests

UA = "MarketForge/1.0 daemon"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feed", required=True)
    ap.add_argument("--iterations", type=int, default=3)
    ap.add_argument("--base", type=float, default=1.0)
    ap.add_argument("--max-errors", type=int, default=2)
    ap.add_argument("--state", default="state.json")
    ap.add_argument("--out", default="daemon.jsonl")
    ap.add_argument("--max-sleep", type=float, default=300.0)
    a = ap.parse_args()
    try:
        state = json.load(open(a.state))
    except Exception:
        state = {"processed_ids": [], "cursor": None, "runs": 0}
    log = open(a.out, "a")
    errors = 0
    for it in range(1, a.iterations + 1):
        t0 = time.time()
        try:
            r = requests.get(a.feed, timeout=20, headers={"User-Agent": UA})
            ms = int((time.time() - t0) * 1000)
            if r.status_code in (429, 503):
                raise RuntimeError("retryable %d" % r.status_code)
            r.raise_for_status()
            data = r.json()
            items = data.get("jobs") or data.get("gigs") or data.get("servers") or data.get("items") or []
            new = [x for x in items if str(x.get("id") or x.get("slug") or x.get("name") or "") not in state["processed_ids"]]
            rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "iter": it, "action": "poll",
                   "status": r.status_code, "ms": ms, "items": len(items), "new": len(new)}
            errors = 0
        except Exception as e:
            ms = int((time.time() - t0) * 1000)
            errors += 1
            rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "iter": it, "action": "poll",
                   "status": 0, "ms": ms, "error": type(e).__name__ + ": " + str(e)[:80], "errors": errors}
        log.write(json.dumps(rec) + "\n"); log.flush()
        print(json.dumps(rec))
        state["runs"] = state.get("runs", 0) + 1
        json.dump(state, open(a.state, "w"))
        if errors >= a.max_errors:
            state["stopped"] = "STOP-ERROR"
            json.dump(state, open(a.state, "w"))
            print("STOP-ERROR setelah", errors, "error berturut-turut")
            sys.exit(2)
        if it < a.iterations:
            sleep = 0 if errors == 0 else min(a.max_sleep, a.base * (2 ** errors) + random.uniform(0, 0.5))
            if sleep:
                print("backoff %.2fs" % sleep)
                time.sleep(sleep)


if __name__ == "__main__":
    main()
