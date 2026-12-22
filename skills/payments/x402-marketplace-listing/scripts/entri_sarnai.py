#!/usr/bin/env python3
"""entri_sarnai.py — kirim seluruh katalog ke board.sarnai.dev (gratis, tanpa auth).

Skema yang TERBUKTI (dibaca dari https://board.sarnai.dev/listing-format.json):
  payment_methods  : [{"type": "x402"}]              ← HANYA field type; asset/network/price ditolak extra_forbidden
  payment_options  : [{network, asset, pay_to, amount, unit}]
  submitted_by     : wallet pemilik (tanpa ini = tamu, ±20/24 jam; dengan ini ±60/menit)

Idempoten: 409 duplicate_listing dihitung SUDAH ADA, bukan gagal.

Pakai:
  python3 entri_sarnai.py [--katalog /var/www/x402/katalog-final.json] [--jeda 1.1] [--batas N]
"""
import argparse, json, re, time

import requests

H = {"User-Agent": "data-bot-entri/1.0", "Content-Type": "application/json", "Accept": "application/json"}
WALLET = "0x40019aeB0eD55914aa25429160a40691507434a0"
USDC_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"


def kirim(produk, jeda, batas):
    ok = dup = gagal = 0
    for i, x in enumerate(produk[:batas] if batas else produk, 1):
        body = {
            "name": x["name"][:190],
            "description": (x.get("description") or "")[:900],
            "endpoint_url": f"https://data-bot.my.id/x402/{x['slug']}.php",
            "payment_methods": [{"type": "x402"}],
            "payment_options": [{
                "network": "eip155:8453", "asset": USDC_BASE, "pay_to": WALLET,
                "amount": f"{float(x.get('price_usdc') or 0):.4f}", "unit": "call",
            }],
            "submitted_by": WALLET, "submit": True,
        }
        try:
            r = requests.post("https://board.sarnai.dev/listings", json=body, headers=H, timeout=45)
            if r.status_code in (200, 201):
                ok += 1
            elif r.status_code == 409:
                dup += 1
            else:
                gagal += 1
            print(f"{i:3d} {x['slug']:22} {r.status_code} {r.text[:70]}", flush=True)
        except Exception as e:
            gagal += 1
            print(f"{i:3d} {x['slug']:22} ERR {type(e).__name__}", flush=True)
        time.sleep(jeda)
    print(f"SELESAI baru={ok} duplikat={dup} gagal={gagal}")


def status(listing_id):
    r = requests.get(f"https://board.sarnai.dev/listings/{listing_id}/status", headers=H, timeout=20)
    return r.json() if r.status_code == 200 else {"state": f"http{r.status_code}"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--katalog", default="/var/www/x402/katalog-final.json")
    ap.add_argument("--jeda", type=float, default=1.1)
    ap.add_argument("--batas", type=int, default=0)
    a = ap.parse_args()
    kirim(json.load(open(a.katalog))["produk"], a.jeda, a.batas)
