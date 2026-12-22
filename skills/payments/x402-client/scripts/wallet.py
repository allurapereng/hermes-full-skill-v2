#!/usr/bin/env python3
"""wallet.py — dompet burner + saldo + ledger anggaran x402 (v1 & v2)."""
import argparse
import json
import os
import sqlite3
import time
from pathlib import Path

import httpx
from eth_account import Account

BASE = Path(os.environ.get("HERMES_X402_DIR", "~/.hermes/x402")).expanduser()
WALLET = BASE / "wallet.json"
LEDGER = BASE / "spend.db"

RPC = {
    "eip155:84532": os.environ.get("HERMES_X402_RPC_SEPOLIA", "https://sepolia.base.org"),
    "eip155:8453": os.environ.get("HERMES_X402_RPC", "http://127.0.0.1:8588/base"),
}
USDC = {
    "eip155:84532": "0x036CbD53842c5426634e7929541eC2318f3dCF7e",
    "eip155:8453": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
}
CAP_CALL = float(os.environ.get("HERMES_X402_MAX_USD_PER_CALL", "0.05"))
CAP_DAY = float(os.environ.get("HERMES_X402_MAX_USD_PER_DAY", "1.00"))


def load():
    if not WALLET.exists():
        raise SystemExit("dompet belum ada — jalankan: wallet.py init  (atau import --key-file)")
    return json.loads(WALLET.read_text())


def db():
    BASE.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(LEDGER)
    con.execute("""CREATE TABLE IF NOT EXISTS spend(
        ts REAL, host TEXT, url TEXT, atomic TEXT, decimals INT, usd REAL, tx TEXT)""")
    return con


def spent_today() -> float:
    con = db()
    r = con.execute("SELECT COALESCE(SUM(usd),0) FROM spend WHERE ts > ?", (time.time() - 86400,)).fetchone()
    return float(r[0])


def _tulis(acct, network):
    BASE.mkdir(parents=True, exist_ok=True)
    WALLET.write_text(json.dumps({"address": acct.address, "key": acct.key.hex(), "network": network}))
    WALLET.chmod(0o600)


def cmd_init(a):
    if WALLET.exists() and not a.force:
        raise SystemExit(f"dompet sudah ada: {load()['address']} (pakai --force untuk ganti)")
    acct = Account.create()
    _tulis(acct, a.network)
    print(f"alamat {acct.address}\nnetwork {a.network}\nfile {WALLET}")


def cmd_import(a):
    if a.key_file:
        raw = Path(a.key_file).read_text().strip()
    else:
        raw = a.key
    acct = Account.from_key(raw)
    _tulis(acct, a.network)
    print(f"impor {acct.address}")


def cmd_address(a):
    print(load()["address"])


def cmd_balance(a):
    w = load()
    net = a.network or w["network"]
    data = "0x70a08231" + w["address"][2:].lower().rjust(64, "0")
    try:
        j = httpx.post(RPC[net], json={"jsonrpc": "2.0", "id": 1, "method": "eth_call",
                                      "params": [{"to": USDC[net], "data": data}, "latest"]},
                       timeout=20).json()
        raw = int(j.get("result", "0x0"), 16)
        print(f"{raw / 10**6:.6f} USDC ({net})")
    except Exception as e:
        print(f"gagal baca saldo via {RPC[net]}: {e}")


def cmd_budget(a):
    left = CAP_DAY - spent_today()
    print(f"cap/panggilan ${CAP_CALL:.2f} | terpakai 24 jam ${spent_today():.4f} | "
          f"sisa ${max(0, left):.4f} dari ${CAP_DAY:.2f}")
    print(f"network diizinkan: {os.environ.get('HERMES_X402_NETWORKS', 'eip155:8453,base')}")
    if left <= 0:
        raise SystemExit("anggaran harian habis")


def catat(host, url, atomic, decimals, usd, tx):
    con = db()
    con.execute("INSERT INTO spend VALUES(?,?,?,?,?,?,?)",
                (time.time(), host, url, str(atomic), int(decimals), float(usd), tx or ""))
    con.commit()


def cmd_record(a):
    catat(a.host, a.url, a.atomic, a.decimals, a.usd, a.tx)
    print("tercatat")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init"); i.add_argument("--network", default="eip155:8453"); i.add_argument("--force", action="store_true")
    m = sub.add_parser("import"); m.add_argument("--key", default=""); m.add_argument("--key-file", default="")
    m.add_argument("--network", default="eip155:8453")
    sub.add_parser("address")
    b = sub.add_parser("balance"); b.add_argument("--network")
    sub.add_parser("budget")
    r = sub.add_parser("record")
    for f in ("host", "url", "atomic", "tx"):
        r.add_argument(f"--{f}", required=True)
    r.add_argument("--decimals", type=int, default=6)
    r.add_argument("--usd", type=float, required=True)
    a = ap.parse_args()
    globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    main()
