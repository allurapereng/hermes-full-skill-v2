#!/usr/bin/env python3
"""server.py — bungkus MCP untuk x402-client (tools: probe/fetch/budget/discovery).

Jalan: /root/hermes3d/venv/bin/python server.py     (streamable HTTP di 127.0.0.1:8790/mcp)
"""
import base64
import io
import json
import os
import sys
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))

import wallet  # noqa: E402
import x402pay  # noqa: E402
from fastmcp import FastMCP  # noqa: E402

mcp = FastMCP("x402-client")


def _b64(d):
    try:
        s = (d or "").strip().replace("-", "+").replace("_", "/")
        return json.loads(base64.b64decode(s + "=" * (-len(s) % 4)))
    except Exception:
        return {}


@mcp.tool
def x402_probe(url: str, allow_mainnet: bool = False) -> dict:
    """Cek harga resource x402 (HTTP 402) tanpa membayar. Kembalikan harga USDC, jaringan, payTo."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        r, acc = x402pay.call(url, dry=True, allow_mainnet=allow_mainnet)
    if acc is None:
        return {"ok": r.status_code != 402, "status": r.status_code,
                "catatan": "bukan 402 / tanpa challenge" if r.status_code != 402 else "challenge tak terbaca"}
    return {"ok": True, "status": r.status_code, "price_usdc": x402pay.usd_of(acc),
            "network": acc.get("network"), "payTo": acc.get("payTo"),
            "asset": acc.get("asset"), "scheme": acc.get("scheme")}


@mcp.tool
def x402_fetch(url: str, method: str = "GET", data: str | None = None,
               max_usd: float | None = None, allow_mainnet: bool = False,
               limit: int = 6000) -> dict:
    """Ambil resource berbayar: bayar USDC lewat x402 bila harga <= cap, lalu kembalikan isi (maks limit char)."""
    body = json.dumps(json.loads(data), separators=(",", ":")) if data else None
    buf = io.StringIO()
    with redirect_stdout(buf):
        r, acc = x402pay.call(url, method=method, body=body, max_usd=max_usd,
                              allow_mainnet=allow_mainnet)
    out = {"ok": r.status_code == 200, "status": r.status_code}
    if acc:
        out.update({"price_usdc": x402pay.usd_of(acc), "network": acc.get("network"),
                    "payTo": acc.get("payTo")})
    resp = r.headers.get("X-PAYMENT-RESPONSE") or r.headers.get("PAYMENT-RESPONSE")
    if resp:
        s = _b64(resp)
        out["tx"] = s.get("transaction") or s.get("txHash")
        out["settled"] = bool(s.get("success") or out.get("tx"))
    try:
        out["body"] = r.json()
    except Exception:
        out["body"] = r.text[:limit]
    return out


@mcp.tool
def x402_budget() -> dict:
    """Sisa anggaran harian, cap per panggilan, dan saldo USDC dompet burner."""
    w = wallet.load()
    return {"address": w["address"], "network": w.get("network"),
            "cap_call_usd": wallet.CAP_CALL, "cap_day_usd": wallet.CAP_DAY,
            "spent_24h_usd": wallet.spent_today(),
            "left_usd": max(0, wallet.CAP_DAY - wallet.spent_today())}


@mcp.tool
def x402_discovery(query: str, limit: int = 10) -> dict:
    """Cari resource x402 di katalog data-bot.my.id berdasarkan kata kunci."""
    buf = io.StringIO()
    with redirect_stdout(buf):
        x402pay.cmd_discovery(type("A", (), {"query": query, "limit": limit})())
    return {"ok": True, "text": buf.getvalue()[:4000]}


if __name__ == "__main__":
    host = os.environ.get("HERMES_X402_MCP_HOST", "127.0.0.1")
    port = int(os.environ.get("HERMES_X402_MCP_PORT", "8790"))
    mcp.run(transport="streamable-http", host=host, port=port, path="/mcp")
