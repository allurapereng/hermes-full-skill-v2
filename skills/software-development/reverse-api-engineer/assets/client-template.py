#!/usr/bin/env python3
"""Client template. Keep the plumbing, replace ENDPOINTS with the real map.

Env:
  RAE_BASE_URL  required, e.g. https://api.example.com
  RAE_BEARER    optional bearer token
  RAE_COOKIE    optional raw Cookie header
  RAE_ORIGIN    optional Origin header
  RAE_REFERER   optional Referer header
  RAE_UA        optional User-Agent override

  python3 client.py --method GET --path /v1/health
  python3 client.py --method POST --path /v1/thing --body '{"q":"x"}'
  python3 client.py --method GET --path /v1/thing --query page=2
  python3 client.py --method GET --path /v1/thing --raw
"""

import argparse
import json
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = os.environ.get("RAE_BASE_URL", "").rstrip("/")
BEARER = os.environ.get("RAE_BEARER")
COOKIE = os.environ.get("RAE_COOKIE")
ORIGIN = os.environ.get("RAE_ORIGIN")
REFERER = os.environ.get("RAE_REFERER")
UA = os.environ.get(
    "RAE_UA",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
)

TIMEOUT = float(os.environ.get("RAE_TIMEOUT", "30"))
MAX_RETRIES = int(os.environ.get("RAE_RETRIES", "3"))
MAX_BODY = 4 * 1024 * 1024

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

# Replace with the endpoints from the map. [observed] rows only.
ENDPOINTS = {
    "health": {"method": "GET", "path": "/v1/health", "auth": False},
}


class GateError(Exception):
    """Raised when the server gates the call. Carries the plan, if named."""

    def __init__(self, status, kind, plan=None, message=None, payload=None):
        self.status = status
        self.kind = kind
        self.plan = plan
        self.message = message
        self.payload = payload
        detail = message or kind
        if plan:
            detail = "%s (plan required: %s)" % (detail, plan)
        super().__init__("HTTP %s - %s" % (status, detail))

    def to_dict(self):
        return {
            "gate": True,
            "status": self.status,
            "kind": self.kind,
            "plan_required": self.plan,
            "message": self.message,
        }


class Client:
    def __init__(self, base_url=None, bearer=None, cookie=None, origin=None, referer=None):
        self.base_url = (base_url or BASE_URL).rstrip("/")
        self.bearer = bearer if bearer is not None else BEARER
        self.cookie = cookie if cookie is not None else COOKIE
        self.origin = origin if origin is not None else ORIGIN
        self.referer = referer if referer is not None else REFERER

    def _headers(self, has_body):
        headers = {
            "user-agent": UA,
            "accept": "application/json, text/plain, */*",
            "accept-language": "en-US,en;q=0.9",
        }
        if has_body:
            headers["content-type"] = "application/json"
        if self.origin:
            headers["origin"] = self.origin
        if self.referer:
            headers["referer"] = self.referer
        if self.cookie:
            headers["cookie"] = self.cookie
        if self.bearer:
            headers["authorization"] = "Bearer " + self.bearer
        return headers

    def _url(self, path, query=None):
        if path.startswith("http"):
            url = path
        else:
            url = self.base_url + ("" if path.startswith("/") else "/") + path
        if query:
            sep = "&" if "?" in url else "?"
            url = url + sep + urllib.parse.urlencode(query)
        return url

    def request(self, method, path, query=None, body=None, retries=None):
        method = method.upper()
        url = self._url(path, query)
        data = None
        if body is not None:
            data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        limit = MAX_RETRIES if retries is None else retries
        attempt = 0

        while True:
            req = urllib.request.Request(url, data=data, method=method, headers=self._headers(data is not None))
            try:
                with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                    raw = resp.read(MAX_BODY)
                    return self._parse(raw, resp.headers.get("content-type", ""))
            except urllib.error.HTTPError as exc:
                raw = exc.read(MAX_BODY) if exc.fp else b""
                hdrs = exc.headers
                if (exc.code == 429 or 500 <= exc.code < 600) and attempt < limit:
                    delay = self._backoff(attempt, hdrs.get("retry-after") if hdrs else None)
                    time.sleep(delay)
                    attempt += 1
                    continue
                raise self._gate(exc.code, raw) from None
            except Exception:
                if attempt < limit:
                    time.sleep(self._backoff(attempt, None))
                    attempt += 1
                    continue
                raise

    @staticmethod
    def _backoff(attempt, retry_after):
        if retry_after:
            try:
                return min(60.0, float(retry_after))
            except ValueError:
                pass
        return min(30.0, 2 ** attempt + random.random())

    @staticmethod
    def _parse(raw, content_type):
        text = raw.decode("utf-8", "replace")
        if "json" in (content_type or "") or text[:1] in ("{", "["):
            try:
                return json.loads(text)
            except ValueError:
                return {"raw": text}
        return {"raw": text}

    @staticmethod
    def _gate(status, raw):
        text = raw.decode("utf-8", "replace")
        low = text.lower()
        signals = [w for w in GATE_BODY if w in low]
        kind = GATE_STATUS.get(status) or ("soft_gate" if signals else "http_error")
        plan = None
        message = None
        try:
            payload = json.loads(text)
        except ValueError:
            payload = None
        if isinstance(payload, dict):
            for key in PLAN_KEYS:
                if isinstance(payload.get(key), (str, int)):
                    plan = payload[key]
                    break
            for key in ("message", "error", "detail"):
                if isinstance(payload.get(key), str):
                    message = payload[key][:300]
                    break
        return GateError(status, kind, plan, message, payload)

    def call(self, name, **kwargs):
        spec = ENDPOINTS[name]
        return self.request(spec["method"], spec["path"], **kwargs)


def main():
    ap = argparse.ArgumentParser(description="Client for the reversed API.")
    ap.add_argument("--method", default="GET")
    ap.add_argument("--path", required=True)
    ap.add_argument("--query", action="append", default=[], metavar="K=V")
    ap.add_argument("--body", default=None)
    ap.add_argument("--raw", action="store_true", help="print the parsed body only")
    ap.add_argument("--retries", type=int, default=None)
    args = ap.parse_args()

    if not BASE_URL and not args.path.startswith("http"):
        print(json.dumps({"error": "RAE_BASE_URL is not set"}), file=sys.stderr)
        return 1

    query = {}
    for pair in args.query:
        if "=" in pair:
            k, v = pair.split("=", 1)
            query[k] = v

    client = Client()
    try:
        result = client.request(args.method, args.path, query=query or None, body=args.body, retries=args.retries)
    except GateError as gate:
        print(json.dumps(gate.to_dict(), indent=2))
        return 2

    print(json.dumps(result if not args.raw else result.get("raw", result), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
