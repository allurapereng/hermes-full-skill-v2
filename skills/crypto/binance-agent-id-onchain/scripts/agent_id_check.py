#!/usr/bin/env python3
"""Baca status Binance Agent ID untuk satu atau beberapa wallet di BNB Smart Chain.

    python3 agent_id_check.py 0xabc… [0xdef… …]

Mencetak per wallet: bnb, nonce, balanceOf(registry), dan nama .ai (handleOf).
Tidak butuh kunci, tidak menulis apa pun — read-only lewat RPC publik.

Kenapa skrip ini ada: gerbang Agent ID sering dibaca salah dari UI aplikasi (dompet utama vs
Agentic Wallet). Registry 0x60B9…022F adalah satu-satunya sumber kebenaran.
"""
from __future__ import annotations

import json
import sys
import urllib.request

from Crypto.Hash import keccak

RPCS = [
    "https://bsc-dataseed.binance.org",
    "https://bsc.publicnode.com",
]
REGISTRY = "0x60B9262456dE011F7d15a54CdD8c48bAaa8B022F"


def selector(sig: str) -> str:
    k = keccak.new(digest_bits=256)
    k.update(sig.encode())
    return "0x" + k.hexdigest()[:8]


def rpc(method: str, params: list) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    last = None
    for url in RPCS:
        try:
            req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=25).read())
        except Exception as exc:  # noqa: BLE001 - coba RPC berikutnya
            last = exc
    raise SystemExit(f"semua RPC gagal: {last}")


def decode_string(hexdata: str) -> str:
    """ABI-decode string: word0 offset, word1 length, lalu byte UTF-8."""
    raw = bytes.fromhex(hexdata[2:] if hexdata.startswith("0x") else hexdata)
    if len(raw) < 64:
        return ""
    length = int.from_bytes(raw[32:64], "big")
    if length == 0 or length > len(raw) - 64:
        return ""
    return raw[64:64 + length].decode("utf-8", errors="replace")


def status(wallet: str) -> dict:
    pad = "0" * 24 + wallet[2:].lower()
    bnb = int(rpc("eth_getBalance", [wallet, "latest"])["result"], 16) / 1e18
    nonce = int(rpc("eth_getTransactionCount", [wallet, "latest"])["result"], 16)
    balance = int(
        rpc("eth_call", [{"to": REGISTRY, "data": selector("balanceOf(address)") + pad}, "latest"])["result"], 16
    )
    handle = decode_string(
        rpc("eth_call", [{"to": REGISTRY, "data": selector("handleOf(address)") + pad}, "latest"])["result"]
    )
    return {"wallet": wallet, "bnb": bnb, "nonce": nonce, "agent_id": balance, "handle": handle}


def main() -> int:
    wallets = [a for a in sys.argv[1:] if a.startswith("0x") and len(a) == 42]
    if not wallets:
        print(__doc__)
        return 2
    for w in wallets:
        s = status(w)
        verdict = (
            "SIAP (Agent ID ada)"
            if s["agent_id"] > 0
            else ("dana ada, mint belum" if s["bnb"] > 0 and s["nonce"] == 0 else "BELUM ADA Agent ID")
        )
        print(
            f"{s['wallet']}\n  bnb={s['bnb']:.9f}  nonce={s['nonce']}  agentID={s['agent_id']}"
            f"  handle={s['handle'] or '-'}\n  → {verdict}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
