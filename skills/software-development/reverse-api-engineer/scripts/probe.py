#!/usr/bin/env python3
"""probe.py - replay one endpoint with retries, backoff, and gate classification.

    python3 probe.py --url https://api.example.com/v1/thing --method POST \
        --body '{"q":"x"}' --bearer "$TOKEN"

Prints a JSON report on stdout. Exit 2 when a gate is detected, 1 on transport error.
"""

import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.request

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)
MAX = 4 * 1024 * 1024

GATE_STATUS = {
    401: "auth_required",
    402: "payment_required",
    403: "forbidden_or_gate",
    429: "rate_limited",
}
GATE_BODY = (
    "upgrade", "paywall", "requires_plan", "plan_required", "limit_reached",
    "quota_exceeded", "insufficient_credits", "out_of_credits", "trial_expired",
)
PLAN_KEYS = ("required_plan", "requires_plan", "plan_required", "upgrade_to", "minimum_plan", "plan", "tier")


def classify(status, body_text):
    low = body_text.lower()
    signals = [w for w in GATE_BODY if w in low]
    kind = GATE_STATUS.get(status)
    if not kind and not signals:
        return None
    out = {"gate": True, "kind": kind or "soft_gate", "signals": signals[:5]}
    try:
        payload = json.loads(body_text)
    except Exception:
        return out
    if isinstance(payload, dict):
        for key in PLAN_KEYS:
            if key in payload and isinstance(payload[key], (str, int)):
                out["plan_required"] = payload[key]
                break
        for key in ("message", "error", "detail"):
            if isinstance(payload.get(key), str):
                out["message"] = payload[key][:300]
                break
    return out


def send(method, url, headers, data, timeout, retries):
    attempt = 0
    while True:
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, dict(resp.headers.items()), resp.read(MAX)
        except urllib.error.HTTPError as exc:
            body = exc.read(MAX) if exc.fp else b""
            hdrs = dict(exc.headers.items()) if exc.headers else {}
            retryable = exc.code == 429 or 500 <= exc.code < 600
            if retryable and attempt < retries:
                ra = hdrs.get("retry-after") or hdrs.get("Retry-After")
                delay = float(ra) if ra and ra.replace(".", "", 1).isdigit() else min(30, 2 ** attempt + random.random())
                time.sleep(delay)
                attempt += 1
                continue
            return exc.code, hdrs, body
        except Exception as exc:
            if attempt < retries:
                time.sleep(min(30, 2 ** attempt + random.random()))
                attempt += 1
                continue
            return 0, {}, ("%s: %s" % (type(exc).__name__, exc)).encode()


def main():
    ap = argparse.ArgumentParser(description="Replay one endpoint safely.")
    ap.add_argument("--url", required=True)
    ap.add_argument("--method", default="GET")
    ap.add_argument("--body", default=None)
    ap.add_argument("--header", action="append", default=[], metavar="K:V")
    ap.add_argument("--cookie", default=None)
    ap.add_argument("--bearer", default=None)
    ap.add_argument("--origin", default=None)
    ap.add_argument("--referer", default=None)
    ap.add_argument("--timeout", type=float, default=25.0)
    ap.add_argument("--retries", type=int, default=3)
    args = ap.parse_args()

    headers = {"user-agent": UA, "accept": "application/json, */*"}
    if args.origin:
        headers["origin"] = args.origin
    if args.referer:
        headers["referer"] = args.referer
    if args.cookie:
        headers["cookie"] = args.cookie
    if args.bearer:
        headers["authorization"] = "Bearer " + args.bearer
    for raw in args.header:
        if ":" in raw:
            k, v = raw.split(":", 1)
            headers[k.strip()] = v.strip()

    data = None
    if args.body is not None:
        data = args.body.encode()
        headers.setdefault("content-type", "application/json")

    status, resp_headers, raw = send(args.method.upper(), args.url, headers, data, args.timeout, args.retries)
    body = raw.decode("utf-8", "replace")
    try:
        parsed = json.loads(body)
    except Exception:
        parsed = body[:4000]

    gate = classify(status, body)
    print(json.dumps({
        "request": {"method": args.method.upper(), "url": args.url},
        "status": status,
        "headers": resp_headers,
        "retry_after": resp_headers.get("retry-after") or resp_headers.get("Retry-After"),
        "gate": gate,
        "body": parsed,
    }, indent=2))

    if status == 0:
        return 1
    return 2 if gate else 0


if __name__ == "__main__":
    sys.exit(main())
