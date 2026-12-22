#!/usr/bin/env python3
"""siwx_registry.py — daftarkan origin dan/atau resource ke registri x402scan lewat SIWX.

Kenapa ada: registrasi ini SIWX (CAIP-122 + EIP-191), header `SIGN-IN-WITH-X` wajib
base64(JSON), dan nonce SEKALI PAKAI — satu resource = satu tantangan baru. Skrip ini
mengerjakan seluruh siklus itu, termasuk paralel 4 worker + retry transien.

Pemakaian:
  python3 siwx_registry.py --origin https://api.contoh.tld --kunci /root/.secrets/wallet.key
  python3 siwx_registry.py --origin https://api.contoh.tld --kunci K --semua-resource \\
      --daftar-slug /path/katalog.json [--pekerja 4] [--proxy user:pass@host:port]

Keluaran: baris jsonl `{url, ok, ket}` di berkas --catat (default ./siwx-catat.jsonl).
Butuh `eth_account` (pakai /usr/bin/python3 di VPS ini, bukan interpreter Hermes).
"""
import argparse
import base64
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

REG_ORIGIN = "https://www.x402scan.com/api/x402/registry/register-origin"
REG_RESOURCE = "https://www.x402scan.com/api/x402/registry/register"
PROXY = None


def curl(args, timeout=40):
    dasar = ["curl", "-sL", "--max-time", str(timeout)]
    if PROXY:
        dasar += ["--socks5-hostname", PROXY]
    return subprocess.run(dasar + args, capture_output=True, text=True).stdout


def tanda_tangan(info, akun):
    """Pesan CAIP-122/EIP-4361 -> EIP-191 -> base64(JSON) untuk header SIGN-IN-WITH-X."""
    from eth_account import Account
    from eth_account.messages import encode_defunct

    baris = [
        f"{info['domain']} wants you to sign in with your Ethereum account:",
        akun.address,
        "",
        info.get("statement", ""),
        "",
        f"URI: {info['uri']}",
        f"Version: {info['version']}",
        f"Chain ID: {int(info['chainId'].split(':')[1])}",
        f"Nonce: {info['nonce']}",
        f"Issued At: {info['issuedAt']}",
    ]
    if info.get("expirationTime"):
        baris.append(f"Expiration Time: {info['expirationTime']}")
    pesan = "\n".join(baris)
    ttd = Account.sign_message(encode_defunct(text=pesan), private_key=akun.key).signature.hex()
    muatan = {k: info[k] for k in ("domain", "uri", "version", "chainId", "type", "nonce", "issuedAt")}
    muatan.update({"address": akun.address, "statement": info.get("statement", ""),
                   "expirationTime": info.get("expirationTime"),
                   "signature": "0x" + ttd.lstrip("0x")})
    return base64.b64encode(json.dumps(muatan).encode()).decode()


def satu(url, endpoint, kunci_muatan, akun):
    """Tantangan baru -> tanda tangan -> POST. Nonce unik per panggilan."""
    for percobaan in range(3):
        badan = curl(["-X", "POST", endpoint, "-H", "content-type: application/json",
                      "-d", json.dumps(kunci_muatan)])
        try:
            ch = json.loads(badan)
        except Exception:
            return url, False, badan[:120]
        info = ((ch.get("extensions") or {}).get("sign-in-with-x") or {}).get("info")
        if not info:
            return url, False, json.dumps(ch)[:120]
        hdr = tanda_tangan(info, akun)
        out = curl(["-X", "POST", endpoint, "-H", "content-type: application/json",
                    "-H", f"SIGN-IN-WITH-X: {hdr}",
                    "-d", json.dumps(kunci_muatan), "-w", "\n%{http_code}"])
        isi, _, kode = out.rpartition("\n")
        if kode.strip() == "200":
            return url, True, isi[:200]
        if kode.strip() not in ("402", "429"):
            return url, False, f"{kode.strip()} {isi[:120]}"
        time.sleep(2 + percobaan * 3)
    return url, False, "gagal setelah 3 percobaan"


def main():
    global PROXY
    p = argparse.ArgumentParser()
    p.add_argument("--origin", required=True)
    p.add_argument("--kunci", required=True, help="berkas private key dompet (0600)")
    p.add_argument("--semua-resource", action="store_true")
    p.add_argument("--daftar-slug", help="katalog.json (memuat produk[].slug) atau satu slug per baris")
    p.add_argument("--pekerja", type=int, default=4)
    p.add_argument("--proxy", help="user:pass@host:port (SOCKS5)")
    p.add_argument("--catat", default="siwx-catat.jsonl")
    a = p.parse_args()
    PROXY = a.proxy

    from eth_account import Account
    akun = Account.from_key(open(a.kunci).read().strip())
    print(f"  dompet penanda tangan: {akun.address}")

    target = [(a.origin, REG_ORIGIN, {"origin": a.origin})]
    if a.semua_resource:
        slug = []
        if a.daftar_slug:
            mentah = open(a.daftar_slug).read()
            if mentah.lstrip().startswith("{"):
                d = json.loads(mentah)
                slug = [x["slug"] for x in d.get("produk") or [] if x.get("slug")]
            else:
                slug = [x.strip() for x in mentah.splitlines() if x.strip()]
        if not slug:
            sys.exit("  --semua-resource butuh --daftar-slug yang berisi slug")
        target += [(f"{a.origin.rstrip('/')}/{s}.php", REG_RESOURCE, {"url": f"{a.origin.rstrip('/')}/{s}.php"})
                   for s in slug]

    ok = gagal = 0
    with open(a.catat, "a") as f, ThreadPoolExecutor(max_workers=max(1, a.pekerja)) as pool:
        futs = [pool.submit(satu, u, e, m, akun) for u, e, m in target]
        for i, fu in enumerate(as_completed(futs), 1):
            url, sukses, ket = fu.result()
            f.write(json.dumps({"url": url, "ok": sukses, "ket": ket}) + "\n")
            f.flush()
            ok += sukses
            gagal += (not sukses)
            if i % 10 == 0 or not sukses:
                print(f"  [{i}/{len(target)}] ok={ok} gagal={gagal} {'' if sukses else ket[:100]}")
    print(f"  SELESAI: {ok} ok · {gagal} gagal · catatan {a.catat}")
    print("  Nilai hasil dari respons registri: registered / public / failed / skipped / deprecated")


if __name__ == "__main__":
    main()
