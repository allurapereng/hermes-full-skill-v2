#!/usr/bin/env python3
"""Ambil alamat kontrak dari halaman scope program Immunefi (publik, tanpa login).

  python3 immunefi_scope.py sky
  python3 immunefi_scope.py sparklend --tulis

Keluaran: SCOPE-<slug>.json (alamat + chainId + label) untuk dipakai scan_massal.py.
"""
import argparse, json, re, sys, urllib.error, urllib.request
from pathlib import Path

D = Path("/root/ladang-dana")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "text/html"}
CHAIN_ID = {"ethereum": 1, "mainnet": 1, "base": 8453, "arbitrum": 42161, "optimism": 10,
            "polygon": 137, "bsc": 56, "avalanche": 43114, "gnosis": 100}


def ambil(slug):
    url = f"https://immunefi.com/bug-bounty/{slug}/information/"
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40)
    return url, r.read(3_000_000).decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("slug"); ap.add_argument("--tulis", action="store_true")
    a = ap.parse_args()
    url, teks = ambil(a.slug)
    t = teks.replace(chr(92) + chr(34), chr(34))
    # alamat 0x + chain dari konteks sekitar
    hasil = []
    for m in re.finditer(r"0x[a-fA-F0-9]{40}", t):
        addr = m.group(0)
        jendela = t[max(0, m.start() - 260): m.start() + 260].lower()
        chain = next((cid for nama, cid in CHAIN_ID.items() if nama in jendela), None)
        if not chain:
            continue
        if addr in (x["address"] for x in hasil):
            continue
        hasil.append({"address": addr, "chainId": chain, "program": a.slug, "url": url})
    print(f"{a.slug}: {len(hasil)} alamat ber-chain terdeteksi")
    from collections import Counter
    print("  per chain:", dict(Counter(h["chainId"] for h in hasil)))
    for h in hasil[:15]:
        print(f"   chain {h['chainId']:>6} {h['address']}")
    if a.tulis:
        f = D / f"SCOPE-{a.slug}.json"
        f.write_text(json.dumps(hasil, indent=1))
        print("ditulis:", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
