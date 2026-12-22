#!/usr/bin/env python3
"""Probe keamanan token SPL langsung ke RPC (tanpa API pihak ketiga).

Pakai:
  python3 token_deep.py <mint> [--rpc <url>] [--key-file <path>]

Kunci RPC dibaca dari berkas (default /root/.secrets/tatum.key) atau env TATUM_KEY.
Jangan pernah menulis kunci ke dalam skrip atau ke laporan.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request

TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
TOKEN_2022 = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"
RPC_DEFAULT = "https://solana-mainnet.gateway.tatum.io"
KEY_DEFAULT = "/root/.secrets/tatum.key"

_CFG = {"rpc": RPC_DEFAULT, "key_file": KEY_DEFAULT}


def kunci() -> str:
    try:
        return open(_CFG["key_file"]).read().strip()
    except Exception:
        return os.environ.get("TATUM_KEY", "")


def rpc(metode: str, params: list, timeout: float = 20.0):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": metode, "params": params}).encode()
    req = urllib.request.Request(_CFG["rpc"], data=body, headers={
        "content-type": "application/json", "x-api-key": kunci(),
        "user-agent": "Mozilla/5.0 (token-deep)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        j = json.loads(r.read())
    if "error" in j:
        raise RuntimeError(str(j["error"])[:160])
    return j.get("result")


def _n(x):
    """Angka aman: field panel/RPC kadang dict/list/None, jangan biarkan float() meledak."""
    if isinstance(x, dict):
        for k in ("total", "nilai", "count", "n", "value", "jumlah"):
            if k in x:
                return _n(x[k])
        return None
    if isinstance(x, (list, tuple)):
        return len(x)
    if isinstance(x, bool) or x is None:
        return None
    try:
        return float(x)
    except Exception:
        return None


def deep(mint: str, top: int = 10) -> dict:
    """Analisa on-chain satu mint. Kembalikan dict + daftar `risiko`."""
    out: dict = {"mint": mint, "ok": False, "risiko": [], "catatan": []}
    try:
        acc = rpc("getAccountInfo", [mint, {"encoding": "jsonParsed"}])
        nilai = (acc or {}).get("value") or {}
        data = nilai.get("data") or {}
        parsed = data.get("parsed") if isinstance(data, dict) else None
        out["program"] = nilai.get("owner")
        out["program_nama"] = ("Token-2022" if out["program"] == TOKEN_2022
                               else "SPL Token" if out["program"] == TOKEN_PROGRAM
                               else out["program"])
        info = (parsed or {}).get("info") or {}
        out["desimal"] = info.get("decimals")
        out["supply_raw"] = info.get("supply")
        out["mint_authority"] = info.get("mintAuthority")
        out["freeze_authority"] = info.get("freezeAuthority")
        out["is_initialized"] = info.get("isInitialized")
        # ekstensi Token-2022 ADA DI DALAM blok parsed, bukan di value.data
        ext = (info.get("extensions") if isinstance(info.get("extensions"), list)
               else (parsed or {}).get("info", {}).get("extensions") or [])
        nama_ext = [e.get("extension") for e in ext if isinstance(e, dict)]
        out["ekstensi"] = nama_ext
        if out["program"] == TOKEN_2022:
            bawah = " ".join(str(x).lower() for x in nama_ext)
            if "transferfee" in bawah:
                out["catatan"].append("Token-2022 punya transfer fee (pajak jual/beli)")
            if "transferhook" in bawah:
                out["risiko"].append("transfer-hook aktif (bisa blokir transfer)")
            if "permanentdelegate" in bawah:
                out["risiko"].append("permanent-delegate (dev bisa tarik token holder)")
        if out["mint_authority"]:
            out["risiko"].append("mint-authority MASIH AKTIF (dev bisa cetak token baru)")
        if out["freeze_authority"]:
            out["risiko"].append("freeze-authority MASIH AKTIF (akun bisa dibekukan)")
        try:
            d = int(out.get("desimal") or 0)
            out["supply"] = int(out.get("supply_raw") or 0) / (10 ** d)
        except Exception:
            out["supply"] = None
        # konsentrasi holder (basis: suplai MINT, bukan suplai beredar)
        try:
            besar = rpc("getTokenLargestAccounts", [mint])
            akun = (besar or {}).get("value") or []
            holders, total = [], 0.0
            for a in akun[:top]:
                v = _n(a.get("uiAmountString")) or _n(a.get("uiAmount")) or 0.0
                holders.append({"alamat": a.get("address"), "jumlah": v})
                total += v
            out["top_holders"] = holders
            if out.get("supply") and total:
                out["top10_pct"] = round(total / out["supply"] * 100, 2)
                if holders:
                    out["top1_pct"] = round(holders[0]["jumlah"] / out["supply"] * 100, 2)
                    if out["top1_pct"] >= 25:
                        out["catatan"].append(f"top1 memegang {out['top1_pct']:.1f}% suplai")
                    if out["top10_pct"] >= 60:
                        out["risiko"].append(f"top10 pegang {out['top10_pct']:.0f}% (terkonsentrasi)")
        except Exception as e:
            out["catatan"].append(f"top holders gagal: {type(e).__name__}")
        try:
            sig = rpc("getSignaturesForAddress", [mint, {"limit": 100}])
            out["tx_terakhir"] = len(sig or [])
            if sig:
                out["tx_terbaru_ts"] = sig[0].get("blockTime")
        except Exception as e:
            out["catatan"].append(f"aktivitas gagal: {type(e).__name__}")
        out["ok"] = True
    except Exception as e:
        out["galat"] = f"{type(e).__name__}: {str(e)[:140]}"
    return out


def ringkas_txt(d: dict) -> str:
    if not d.get("ok"):
        return f"DEEP SCAN gagal: {d.get('galat', 'tidak diketahui')}"
    L = ["DEEP SCAN on-chain (RPC)",
         f"program {d.get('program_nama')} | desimal {d.get('desimal')}"]
    if d.get("supply") is not None:
        L.append(f"suplai {d['supply']:,.0f}".replace(",", "."))
    L.append("mint-authority: " + ("MASIH AKTIF" if d.get("mint_authority") else "dicabut (aman)"))
    L.append("freeze-authority: " + ("MASIH AKTIF" if d.get("freeze_authority") else "dicabut (aman)"))
    if d.get("top10_pct") is not None:
        L.append(f"top10 {d['top10_pct']:.1f}%"
                 + (f" | top1 {d['top1_pct']:.1f}%" if d.get("top1_pct") is not None else ""))
    if d.get("tx_terakhir") is not None:
        L.append(f"transaksi terakhir {d['tx_terakhir']}")
    if d.get("ekstensi"):
        L.append("ekstensi: " + ", ".join(str(x) for x in d["ekstensi"][:4]))
    for c in (d.get("catatan") or [])[:3]:
        L.append(f"catatan: {c}")
    L.append("RISIKO: " + (" | ".join(d["risiko"][:4]) if d.get("risiko") else "tidak ada temuan berbahaya"))
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mint")
    ap.add_argument("--rpc", default=RPC_DEFAULT)
    ap.add_argument("--key-file", default=KEY_DEFAULT)
    a = ap.parse_args()
    _CFG["rpc"] = a.rpc
    _CFG["key_file"] = a.key_file
    hasil = deep(a.mint)
    print(json.dumps(hasil, indent=1, ensure_ascii=False)[:1800])
    print()
    print(ringkas_txt(hasil))
    sys.exit(0 if hasil.get("ok") else 1)


if __name__ == "__main__":
    main()
