#!/usr/bin/env python3
"""PILIH-SELECTOR — baca fungsi yang BENAR-BENAR ada di bytecode, bukan menebak.

Cara kerja: ambil runtime code, kumpulkan pola PUSH4 (0x63 + 4 byte) yang dipakai
sebagai pembanding selektor di dispatch table, lalu terjemahkan tiap selektor lewat
4byte.directory. Hanya nama yang memindahkan nilai yang dipertahankan.

Pemakaian:
  python3 pilih_selector.py --berkas daftar.txt --rantai 8453 --keluar SEL.jsonl
  python3 pilih_selector.py --addr 0xabc... --rantai 8453
"""
import argparse, json, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RPC = {1: ["https://ethereum-rpc.publicnode.com", "https://eth.drpc.org", "https://rpc.flashbots.net"],
       8453: ["https://base.llamarpc.com", "https://base.meowrpc.com", "https://base.gateway.tenderly.co",
               "https://base-rpc.publicnode.com", "https://mainnet.base.org", "https://base.drpc.org"],
       56: ["https://bsc-dataseed.bnbchain.org", "https://bsc-rpc.publicnode.com", "https://bsc-dataseed1.defibit.io"],
       42161: ["https://arb1.arbitrum.io/rpc", "https://arbitrum-one-rpc.publicnode.com"],
       10: ["https://mainnet.optimism.io", "https://optimism-rpc.publicnode.com"],
       137: ["https://polygon-bor-rpc.publicnode.com", "https://polygon-rpc.com"],
       43114: ["https://api.avax.network/ext/bc/C/rpc", "https://avalanche-c-chain-rpc.publicnode.com"],
       59144: ["https://rpc.linea.build", "https://linea-rpc.publicnode.com"]}
KATA = ("withdraw", "sweep", "rescue", "recover", "claim", "harvest", "release", "collect",
        "drain", "skim", "mint", "redeem", "emergency", "distribute", "tap", "drip", "faucet",
        "pay", "payout", "cash", "exit", "quit", "close")
SEEN = {}


def rpc(ch, method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for url in RPC[ch]:
        try:
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                                 "User-Agent": "Mozilla/5.0"})
            j = json.loads(urllib.request.urlopen(req, timeout=12).read())
            if "result" in j:
                return j["result"]
        except Exception as e:
            time.sleep(1.0 if "429" in str(e) else 0.25)
    return None


def nama(sel):
    if sel in SEEN:
        return SEEN[sel]
    try:
        url = f"https://www.4byte.directory/api/v1/signatures/?hex_signature={sel}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=15).read())
        hasil = sorted(x["text_signature"] for x in d.get("results", []))
        SEEN[sel] = hasil
        return hasil
    except Exception:
        SEEN[sel] = []
        return []


def kerja(addr, ch):
    kode = rpc(ch, "eth_getCode", [addr, "latest"])
    if not kode or kode in ("0x", "0x0"):
        return []
    biner = bytes.fromhex(kode[2:])
    sels = set()
    i = 0
    while i < len(biner) - 4:
        if biner[i] == 0x63:                      # PUSH4
            sel = "0x" + biner[i + 1:i + 5].hex()
            if sel not in ("0x00000000", "0xffffffff"):
                sels.add(sel)
        i += 1
    keluar = []
    for sel in sorted(sels):
        for s in nama(sel)[:2]:
            if any(k in s.lower() for k in KATA):
                keluar.append({"addr": addr, "chain": ch, "selector": sel, "fn": s,
                               "keyakinan": "tinggi" if sels else "rendah"})
                break
    return keluar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--berkas", default="")
    ap.add_argument("--addr", default="")
    ap.add_argument("--rantai", type=int, default=8453)
    ap.add_argument("--pekerja", type=int, default=8)
    ap.add_argument("--keluar", default="")
    a = ap.parse_args()
    addrs = [a.addr] if a.addr else [x.strip() for x in Path(a.berkas).read_text().split() if x.strip()]
    print(f"{len(addrs)} kontrak · rantai {a.rantai}")
    hasil = []
    with ThreadPoolExecutor(max_workers=a.pekerja) as ex:
        for r in ex.map(lambda x: kerja(x, a.rantai), addrs):
            hasil.extend(r)
    print(f"selektor bernilai: {len(hasil)} dari {len(addrs)} kontrak")
    if a.keluar:
        Path(a.keluar).write_text("\n".join(json.dumps(h) for h in hasil) + ("\n" if hasil else ""))
        print("ditulis:", a.keluar)
    for h in hasil[:25]:
        print(f"  {h['addr'][:12]} {h['selector']} {h['fn']}")


if __name__ == "__main__":
    main()
