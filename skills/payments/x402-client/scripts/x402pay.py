#!/usr/bin/env python3
"""x402pay.py — klien x402 (v1 & v2): probe harga, bayar EIP-3009, ambil, cache receipt."""
import argparse
import base64
import hashlib
import json
import os
import secrets
import sys
import time
from pathlib import Path

import httpx
from eth_account import Account
from eth_account.messages import encode_typed_data

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import wallet  # noqa: E402

CHAIN = {"eip155:8453": 8453, "eip155:84532": 84532, "base": 8453, "base-sepolia": 84532}
ASSETS = {
    "eip155:8453": {"0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"},
    "eip155:84532": {"0x036cbd53842c5426634e7929541ec2318f3dcf7e"},
    "base": {"0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"},
    "base-sepolia": {"0x036cbd53842c5426634e7929541ec2318f3dcf7e"},
}
HOSTS = [h.strip().lower() for h in os.environ.get(
    "HERMES_X402_ALLOWED_HOSTS", "data-bot.my.id,api.data-bot.my.id").split(",") if h.strip()]
NETS = [n.strip() for n in os.environ.get("HERMES_X402_NETWORKS", "eip155:8453,base").split(",") if n.strip()]
CACHE = wallet.BASE / "receipts"
UA = "hermes-x402-client/1.1"
MAINNET = os.environ.get("HERMES_X402_MAINNET", "1") != "0"


def b64d(s: str) -> dict:
    s = s.strip().replace("-", "+").replace("_", "/")
    s += "=" * (-len(s) % 4)
    return json.loads(base64.b64decode(s))


def b64e(d: dict) -> str:
    return base64.b64encode(json.dumps(d, separators=(",", ":")).encode()).decode()


def rkey(method, url, body) -> str:
    return hashlib.sha256(f"{method}|{url}|{body or ''}".encode()).hexdigest()[:24]


def cached(method, url, body):
    f = CACHE / f"{rkey(method, url, body)}.json"
    if f.exists():
        d = json.loads(f.read_text())
        if time.time() - d["ts"] < 600:
            return d["payload"]
    return None


def save_receipt(method, url, body, payload):
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{rkey(method, url, body)}.json").write_text(json.dumps({"ts": time.time(), "payload": payload}))


def decl(a) -> int:
    e = a.get("extra") or {}
    if e.get("decimals") is not None:
        return int(e["decimals"])
    return 6


def amount_of(a) -> int:
    v = a.get("maxAmountRequired") if a.get("maxAmountRequired") is not None else a.get("amount")
    return int(v or 0)


def usd_of(a) -> float:
    return amount_of(a) / 10 ** decl(a)


def pick(accepts):
    for a in accepts or []:
        net = a.get("network")
        if net not in NETS:
            continue
        if a.get("scheme") != "exact":
            continue
        if (a.get("asset") or "").lower() not in ASSETS.get(net, set()):
            continue
        return a
    return None


def sign(a, w):
    net = a["network"]
    chain = CHAIN[net]
    now = int(time.time())
    e = a.get("extra") or {}
    auth = {
        "from": w["address"], "to": a["payTo"], "value": str(amount_of(a)),
        "validAfter": str(now - 60),
        "validBefore": str(now + int(a.get("maxTimeoutSeconds", 120))),
        "nonce": "0x" + secrets.token_bytes(32).hex(),
    }
    typed = {
        "types": {
            "EIP712Domain": [
                {"name": "name", "type": "string"}, {"name": "version", "type": "string"},
                {"name": "chainId", "type": "uint256"}, {"name": "verifyingContract", "type": "address"},
            ],
            "TransferWithAuthorization": [
                {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
                {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
                {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"},
            ],
        },
        "primaryType": "TransferWithAuthorization",
        "domain": {"name": e.get("name", "USD Coin"), "version": e.get("version", "2"),
                   "chainId": chain, "verifyingContract": a["asset"]},
        "message": {**auth, "value": int(auth["value"]),
                    "validAfter": int(auth["validAfter"]), "validBefore": int(auth["validBefore"])},
    }
    sig = Account.sign_message(encode_typed_data(full_message=typed), private_key=w["key"]).signature.hex()
    if not sig.startswith("0x"):
        sig = "0x" + sig
    inner = {"signature": sig, "authorization": auth}
    if a.get("network") in ("base", "base-sepolia") or a.get("maxAmountRequired") is not None:
        # v1 — format yang diterima server kita (X-PAYMENT)
        return {"x402Version": 1, "scheme": "exact", "network": net, "payload": inner}
    return {"x402Version": 2, "accepted": a, "payload": inner}


def pilih_challenge(r):
    """Ambil PaymentRequired: header PAYMENT-REQUIRED (v2) atau body JSON 402 (v1/v2)."""
    hdr = r.headers.get("PAYMENT-REQUIRED") or r.headers.get("X-PAYMENT-REQUIRED")
    if hdr:
        try:
            return b64d(hdr), "header"
        except Exception:
            pass
    try:
        d = r.json()
    except Exception:
        d = {}
    if d.get("accepts"):
        return d, "body"
    return None, None


def call(url, method="GET", body=None, max_usd=None, allow_mainnet=False, dry=False, limit=6000):
    w = wallet.load()
    host = httpx.URL(url).host.lower()
    if HOSTS and not any(host == h or host.endswith("." + h) for h in HOSTS):
        raise SystemExit(f"host {host} di luar allowlist {HOSTS}")
    headers = {"User-Agent": UA}
    if body:
        headers["Content-Type"] = "application/json"
    r = httpx.request(method, url, headers=headers, content=body, timeout=45, follow_redirects=True)
    if r.status_code != 402:
        return r, None
    req, sumber = pilih_challenge(r)
    if not req:
        raise SystemExit("402 tanpa challenge (header PAYMENT-REQUIRED / body accepts)")
    a = pick(req.get("accepts", []))
    if not a:
        raise SystemExit("tidak ada opsi cocok (network/aset/scheme) — cek HERMES_X402_NETWORKS")
    price = usd_of(a)
    print(f"harga {price:.6f} USDC di {a['network']} → {a['payTo']} (challenge {sumber})")
    if price <= 0:
        raise SystemExit("harga 0, tolak")
    cap = max_usd if max_usd is not None else wallet.CAP_CALL
    if price > cap:
        raise SystemExit(f"harga {price:.6f} > cap {cap:.4f} — butuh persetujuan user")
    net = a["network"]
    if net in ("eip155:8453", "base") and not (allow_mainnet or MAINNET):
        raise SystemExit("mainnet butuh --allow-mainnet (atau HERMES_X402_MAINNET=1)")
    left = wallet.CAP_DAY - wallet.spent_today()
    if price > left:
        raise SystemExit(f"anggaran harian kurang (sisa ${max(0, left):.4f})")
    if dry:
        return r, a
    payload = cached(method, url, body)
    if payload:
        print("pakai receipt cache")
    else:
        payload = sign(a, w)
        save_receipt(method, url, body, payload)
        print("ditandatangani")
    headers["X-PAYMENT"] = b64e(payload)
    headers["PAYMENT-SIGNATURE"] = headers["X-PAYMENT"]
    r2 = httpx.request(method, url, headers=headers, content=body, timeout=60, follow_redirects=True)
    resp = r2.headers.get("X-PAYMENT-RESPONSE") or r2.headers.get("PAYMENT-RESPONSE")
    if resp:
        try:
            s = b64d(resp)
        except Exception:
            s = {}
        if s.get("success") or s.get("transaction") or s.get("txHash"):
            tx = s.get("transaction") or s.get("txHash")
            print(f"lunas tx {tx}")
            wallet.catat(host, url, amount_of(a), decl(a), price, tx)
        else:
            print(f"gagal settle: {s.get('errorReason') or s.get('error')} {s.get('errorMessage','')}")
    return r2, a


def cmd_probe(a):
    r, acc = call(a.url, dry=True, allow_mainnet=a.allow_mainnet)
    print(f"status {r.status_code}" + (f" | harga {usd_of(acc):.6f} USDC" if acc else ""))


def cmd_fetch(a):
    body = json.dumps(json.loads(a.data), separators=(",", ":")) if a.data else None
    r, acc = call(a.url, method=a.method, body=body, max_usd=a.max_usd,
                  allow_mainnet=a.allow_mainnet)
    print(f"status {r.status_code}")
    if a.json:
        print(json.dumps(r.json(), ensure_ascii=False)[: a.limit])
    else:
        print(r.text[: a.limit])


def cmd_discovery(a):
    q = (a.query or "").lower()
    try:
        kat = httpx.get("https://data-bot.my.id/katalog.json", timeout=20).json()
        items = kat.get("products") or kat.get("produk") or kat
        if isinstance(items, dict):
            items = list(items.values())
        n = 0
        for it in items:
            teks = json.dumps(it, ensure_ascii=False).lower()
            if q and q not in teks:
                continue
            slug = it.get("slug") or it.get("name") or "?"
            harga = it.get("price_usdc") or it.get("harga_usdc") or it.get("price") or "?"
            print(f"{slug}  ${harga}  {it.get('title') or it.get('judul') or ''}"[:120])
            n += 1
            if n >= a.limit:
                break
        if n == 0:
            print("(tidak ada hasil di katalog)")
    except Exception as e:
        print(f"katalog gagal: {e}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe"); p.add_argument("url"); p.add_argument("--allow-mainnet", action="store_true")
    f = sub.add_parser("fetch")
    f.add_argument("url"); f.add_argument("--method", default="GET"); f.add_argument("--data")
    f.add_argument("--max-usd", type=float); f.add_argument("--allow-mainnet", action="store_true")
    f.add_argument("--limit", type=int, default=6000); f.add_argument("--json", action="store_true")
    d = sub.add_parser("discovery"); d.add_argument("query"); d.add_argument("--limit", type=int, default=10)
    a = ap.parse_args()
    {"probe": cmd_probe, "fetch": cmd_fetch, "discovery": cmd_discovery}[a.cmd](a)


if __name__ == "__main__":
    main()
