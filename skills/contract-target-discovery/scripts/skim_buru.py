#!/usr/bin/env python3
"""skim_buru.py — cari pool dengan surplus (saldo > reserve) lalu ambil lewat skim(wallet).

Aturan (lihat references/skim-surplus.md): pasangan WETH saja, ambang USD kecil (0,05),
satu tx per pair, bukti = saldo/log KITA. Jalankan berputar; hasilnya receh, bukan jackpot.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

RPC = os.environ.get("SKIM_RPC", "http://127.0.0.1:8588/base")
WETH = "0x4200000000000000000000000000000000000006"
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
FACT = [("0x71524B4f93c58fcbF659783284E38825f0622859", "e6a43905"),
        ("0xFDa619b6d20975be80A10332cD39b9a4b0FAa8BB", "e6a43905"),
        ("0x420DD381b31aEf6683db6B902084cB0FFECe40Da", "79bc57d5")]
SEL_SKIM = "0xbc25cf77"
KUNCI = os.environ.get("TM_WALLET_KEY", "/root/.secrets/tm-wallet.key")
TOKEN = os.environ.get("SKIM_TOKEN_FILE", "/root/ladang-dana/TOKEN-BASE.txt")
LEDGER = os.environ.get("SKIM_LEDGER", "/root/onchain-hunt/skim.jsonl")
AMBANG_USD = 0.05


def rpc(method, params):
    for _ in range(3):
        try:
            d = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
            j = json.load(urllib.request.urlopen(urllib.request.Request(
                RPC, data=d, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}), timeout=12))
            if "result" in j:
                return j["result"]
        except Exception:
            time.sleep(0.6)
    return None


def pad(a):
    return a[2:].lower().rjust(64, "0")


def pair_ada(fakta, sel, a, b, extra=None):
    r = rpc("eth_call", [{"to": fakta, "data": "0x" + sel + pad(a) + pad(b) + ((extra or "").rjust(64, "0"))}, "latest"])
    if not r or len(r) < 42:
        return None
    al = "0x" + r[-40:]
    return None if int(al, 16) == 0 else al


def bal20(tok, siapa):
    r = rpc("eth_call", [{"to": tok, "data": "0x70a08231" + pad(siapa)}, "latest"])
    return int(r, 16) if r and len(r) > 2 else 0


def nilai_usd(tok, sat):
    if sat <= 0:
        return 0.0
    des = 6 if tok.lower() == USDC.lower() else 18
    v = sat / 10 ** des
    if tok.lower() == WETH.lower():
        return v * 3000
    if tok.lower() == USDC.lower():
        return v
    return 0.0


def kumpul(tokens, maks_pair=160):
    pasangan, hasil = {}, {}
    for tok in tokens:
        for fakta, sel in FACT:
            pasangan[(fakta, sel, tok, WETH, None)] = None
            if sel == "79bc57d5":
                pasangan[(fakta, sel, tok, WETH, "1")] = None

    def cek(k):
        fakta, sel, a, b, extra = k
        p = pair_ada(fakta, sel, a, b, extra)
        return (a, b, p) if p else None

    with ThreadPoolExecutor(40) as ex:
        for i, r in enumerate(ex.map(cek, list(pasangan))):
            if r:
                hasil[r[2]] = (r[2], r[0], r[1])
            if len(hasil) >= maks_pair:
                break
    return list(hasil.values())


def utama(pairs, wallet, gas):
    for pair, t0, t1 in pairs:
        res = rpc("eth_call", [{"to": pair, "data": "0x0902f1ac"}, "latest"])
        if not res or len(res) < 130:
            continue
        r0, r1 = int(res[2:66], 16), int(res[66:130], 16)
        s0 = max(0, bal20(t0, pair) - r0)
        s1 = max(0, bal20(t1, pair) - r1)
        usd = nilai_usd(t0, s0) + nilai_usd(t1, s1)
        if usd < AMBANG_USD:
            continue
        uji = rpc("eth_call", [{"from": wallet, "to": pair, "data": SEL_SKIM + pad(wallet)}, "latest"])
        rec = {"waktu": time.strftime("%F %T"), "pair": pair, "usd": round(usd, 4),
               "verdict": "skim-lolos" if uji else "skim-revert"}
        if uji and gas >= 0.0005:
            before = int(rpc("eth_getBalance", [wallet, "latest"]) or "0x0", 16)
            out = subprocess.run(["/root/.foundry/bin/cast", "send", pair, SEL_SKIM + pad(wallet),
                                  "--private-key", open(KUNCI).read().strip(), "--rpc-url", RPC, "--json"],
                                 capture_output=True, text=True)
            if out.returncode == 0:
                time.sleep(3)
                after = int(rpc("eth_getBalance", [wallet, "latest"]) or "0x0", 16)
                rec.update({"verdict": "terkirim", "naik": after - before})
            else:
                rec.update({"verdict": "gagal", "galat": out.stderr[:160]})
        open(LEDGER, "a").write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    wallet = subprocess.check_output(["/root/.foundry/bin/cast", "wallet", "address",
                                      "--private-key", open(KUNCI).read().strip()]).decode().strip()
    gas = int(rpc("eth_getBalance", [wallet, "latest"]) or "0x0", 16) / 1e18
    print(f"wallet {wallet} gas {gas:.6f}", flush=True)
    toks = [l.strip() for l in open(TOKEN) if l.strip().startswith("0x")]
    for putaran in range(8):
        utama(kumpul(toks[putaran * 500:]), wallet, gas)
        time.sleep(5)
