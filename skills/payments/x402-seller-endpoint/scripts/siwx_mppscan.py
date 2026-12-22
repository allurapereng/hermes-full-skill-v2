#!/usr/bin/env python3
"""siwx_mppscan.py — daftar origin ke MPPScan (tanda tangan SIWX) + VERIFIKASI ke indeks publik.

Kenapa satu berkas: mendaftar tanpa memeriksa indeks = klaim kosong. Skrip ini melakukan tiga hal berurutan:
  1. SIWX: 402 -> extensions["sign-in-with-x"].info -> tanda tangan EIP-191 atas pesan SIWX -> header
     SIGN-IN-WITH-X = base64(JSON). Format pesan HARUS sesuai spesifikasi x402 (bukan CAIP-122 polos):
     baris akun memakai NAMA rantai ("Ethereum"), `Chain ID:` memakai NOMOR saja ("8453"), dan ditutup blok
     `Resources:` berisi `- <uri>`.
  2. Daftar: POST /api/mpp/register {"url": origin}; respons NDJSON panjang -> dibaca SAMPAI EOF dan baris
     `type:"error"` diperiksa (mis. REALM_MISMATCH = fatal, menghentikan registrasi di endpoint pertama).
  3. Verifikasi: ambil `origin.id` dari baris `done`, lalu GET /api/mpp/services/<id> (ter-gate SIWX).
     JANGAN memverifikasi dengan menyapu `services?limit=100`: sapuan halaman pernah melaporkan "0 cocok"
     padahal listing hidup, jadi "0 cocok" BUKAN bukti ketiadaan.

Jebakan yang sudah mahal: nonce sekali pakai dan hangus walau tanda tangannya salah -> body minta-challenge
WAJIB sama persis dengan body submit; jangan baca `siwx_nonce_used` sebagai "berhasil".

Pakai: SIWX_KEY_FILE=/root/.secrets/tm-wallet.key python3 siwx_mppscan.py <origin>
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

KUNCI = os.environ.get("SIWX_KEY_FILE", "/root/.secrets/tm-wallet.key")
NAMA_RANTAI = {"eip155": "Ethereum", "solana": "Solana"}
REGISTER = "https://mppscan.com/api/mpp/register"
LAYANAN = "https://mppscan.com/api/mpp/services/"   # + <origin_id> — bukan sapuan ?limit=100


def akun():
    from eth_account import Account
    pk = open(KUNCI).read().strip()
    return Account.from_key(pk), pk


def minta(url, body=None, hdr=None, timeout=240, alir=False):
    h = {"User-Agent": "mozilla/5.0", "Accept": "application/json"}
    data = None
    if body is not None:
        h["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    if hdr:
        h.update(hdr)
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if data else "GET")
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        if not alir:
            return r.status, r.read().decode(errors="replace")
        kumpul = []
        while True:
            c = r.read(4096)          # NDJSON: harus dibaca sampai EOF, bukan sekali baca
            if not c:
                break
            kumpul.append(c)
        return r.status, b"".join(kumpul).decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")
    except Exception as e:
        return None, str(e)[:140]


def info_siwx(balas):
    try:
        d = json.loads(balas) or {}
    except Exception:
        return None
    return ((d.get("extensions") or {}).get("sign-in-with-x") or {}).get("info")


def pesan(info, alamat):
    ns = info["chainId"].split(":")[0]
    nomor = info["chainId"].split(":", 1)[1]
    b = [f'{info["domain"]} wants you to sign in with your {NAMA_RANTAI.get(ns, ns)} account:',
         alamat, "", info.get("statement", ""), "",
         f'URI: {info["uri"]}', f'Version: {info["version"]}', f'Chain ID: {nomor}',
         f'Nonce: {info["nonce"]}', f'Issued At: {info["issuedAt"]}']
    if info.get("expirationTime"):
        b.append(f'Expiration Time: {info["expirationTime"]}')
    b.append("Resources:")
    b.append(f'- {info["uri"]}')
    return "\n".join(b)


def header_siwx(info, akun_, pk):
    from eth_account.messages import encode_defunct
    sig = akun_.sign_message(encode_defunct(text=pesan(info, akun_.address)), private_key=pk).signature.hex()
    isi = {k: info.get(k) for k in ("domain", "uri", "version", "chainId", "nonce", "issuedAt")}
    isi.update({"address": akun_.address, "statement": info.get("statement", ""),
                "type": info.get("type", "eip191"), "expirationTime": info.get("expirationTime"),
                "resources": [info["uri"]], "signature": "0x" + sig.lstrip("0x")})
    return {"SIGN-IN-WITH-X": base64.b64encode(json.dumps(isi).encode()).decode()}


def terauth(url, akun_, pk, body=None):
    st, b = minta(url, body)
    if st != 402:
        return st, b
    info = info_siwx(b)
    if not info:
        return st, b
    return minta(url, body, header_siwx(info, akun_, pk))


def main(origin):
    akun_, pk = akun()
    print(f"origin: {origin} | wallet: {akun_.address[:8]}…{akun_.address[-4:]}")

    body = {"url": origin}                       # body challenge == body submit
    st, b = terauth(REGISTER, akun_, pk, body)
    baris = [x for x in b.splitlines() if x.strip()]
    galat = None
    audit = 0
    selesai = None
    for x in baris:
        try:
            d = json.loads(x)
        except Exception:
            continue
        if d.get("type") == "audit":
            audit += 1
            kode = [w.get("code") for w in (d.get("warnings") or [])]
            print(f"  audit {d.get('path')} -> {kode}")
        elif d.get("type") == "error":
            galat = d.get("message")
        elif d.get("type") == "done":
            selesai = d                      # baris ini yang memuat hasil akhir + origin.id
    print(f"  register: {st} | baris NDJSON: {len(baris)} | audit: {audit} | error: {galat or '-'}")
    oid = None
    if selesai:
        oid = (selesai.get("origin") or {}).get("id")
        print(f"  selesai: registered {selesai.get('registered')} / failed {selesai.get('failed')} / "
              f"total {selesai.get('total')} | origin id: {(oid or '-')[:16]}")
        if selesai.get("failedDetails"):
            print(f"  failedDetails: {json.dumps(selesai['failedDetails'])[:400]}")
    if galat:
        print("  -> registrasi TIDAK selesai; perbaiki penyebab di atas lalu ulangi.")
    if not oid:
        print("  (id origin tidak terbaca dari baris done — verifikasi langsung dilewati)")
        return 0

    st2, b2 = terauth(f"{LAYANAN}{oid}", akun_, pk)
    if st2 != 200:
        print(f"  layanan/{oid[:12]}…: {st2} <- {b2[:160]}")
        return 1
    d = json.loads(b2)
    print(f"  TERVERIFIKASI: {d.get('name')} | resourceCount {d.get('resourceCount')} | "
          f"rank {d.get('rank')} | updatedAt {d.get('updatedAt')}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    sys.exit(main(sys.argv[1]))
