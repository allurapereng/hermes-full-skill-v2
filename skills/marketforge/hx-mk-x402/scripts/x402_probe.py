#!/usr/bin/env python3
"""x402_probe.py v1.0.0 — probe endpoint x402 tanpa membayar.
Pakai: python3 x402_probe.py --url <endpoint> --out x402.json
Pasif (tidak mengirim X-PAYMENT), maks 3 GET, rps 1. Python 3.10+."""
import argparse, hashlib, json, re, time
import requests

UA = "MarketForge/1.0 x402-probe"
KNOWN_USDC = {"0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": ("base", 6),
              "0x036cbd53842c5426634e7929541ec2318f3dcf7e": ("base-sepolia", 6)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--method", default="GET")
    ap.add_argument("--data", default="", help="JSON body untuk POST")
    ap.add_argument("--out", default="x402.json")
    a = ap.parse_args()
    u = a.url
    manifest = None
    try:
        p = u.split("//", 1)[0] + "//" + u.split("//", 1)[1].split("/")[0] + "/.well-known/x402"
        time.sleep(1)
        mr = requests.get(p, timeout=15, headers={"User-Agent": UA})
        if mr.status_code == 200:
            manifest = {"url": p, "status": 200, "body": mr.text[:2000],
                        "sha256": hashlib.sha256(mr.content).hexdigest()}
    except Exception:
        pass
    time.sleep(1)
    if a.method.upper() == "POST":
        r = requests.post(u, data=a.data or "{}", timeout=20,
                          headers={"User-Agent": UA, "Content-Type": "application/json"})
    else:
        r = requests.get(u, timeout=20, headers={"User-Agent": UA})
    body = r.text
    sha = hashlib.sha256(r.content).hexdigest()
    accepts, payload = [], None
    if r.status_code == 402:
        try:
            payload = r.json()
        except Exception:
            m = re.search(r"\{.*\}", body, re.S)
            payload = json.loads(m.group(0)) if m else {"raw": body[:400]}
        acc_in = payload.get("accepts") if isinstance(payload, dict) else None
        if not acc_in and isinstance(payload, dict):
            acc_in = [payload]
        for x in (acc_in or []):
            asset = (x.get("asset") or "").lower()
            dec = KNOWN_USDC.get(asset, (x.get("network", "unknown"), 6))[1]
            amt = x.get("maxAmountRequired") or x.get("amount") or x.get("price")
            usd = None
            if amt:
                try:
                    usd = round(int(amt) / (10 ** dec), 6)
                except Exception:
                    usd = None
            accepts.append({"scheme": x.get("scheme") or x.get("priceScheme"), "network": x.get("network"),
                            "asset": asset, "pay_to": x.get("payTo") or x.get("pay_to"),
                            "price_usd": usd, "resource": x.get("resource") or u,
                            "max_timeout_s": x.get("maxTimeoutSeconds")})
    verdict = "X402-OK" if (r.status_code == 402 and accepts and all(a["pay_to"] for a in accepts)) else (
        "X402-NO-PAYTO" if r.status_code == 402 else "NOT-X402")
    rec = {"url": u, "status": r.status_code, "sha256": sha, "manifest": manifest, "accepts": accepts,
           "verdict": verdict, "testnet": any((a.get("network") or "").endswith("sepolia") for a in accepts),
           "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(rec, open(a.out, "w"), indent=1)
    print(json.dumps({"url": u, "status": r.status_code, "verdict": verdict,
                      "accepts": [(x["scheme"], x["network"], x["price_usd"], (x["pay_to"] or "")[:12]) for x in accepts],
                      "manifest": bool(manifest), "testnet": rec["testnet"]}, indent=1))


if __name__ == "__main__":
    main()
