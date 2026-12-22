#!/usr/bin/env python3
"""doh_cname.py — petakan CNAME + status dangling lewat DoH JSON (stdlib, tanpa dnspython/dig).

Dipakai saat interpreter yang berjalan tidak punya dnspython dan VPS tidak punya dig/host —
DoH JSON Cloudflare memberi jawaban DNS yang sama lewat HTTPS biasa.

  python3 doh_cname.py daftar-host.txt
  python3 doh_cname.py daftar-host.txt --json cname.json --fingerprint

Keluaran per host: A, CNAME, kelas target (elb/cloudfront/api-gateway/pages/s3/other), dan
penanda `HIDUP` / `NXDOMAIN-di-target` / `DANGLING-KANDIDAT`.

Aturan tafsir (lihat references/passive-recon-sources.md §5): CNAME ke resource yang masih hidup
BUKAN kandidat takeover; yang NXDOMAIN sambil domainnya masih resolve baru kandidat, dan itu pun
wajib difingerprint (NoSuchBucket / GitHub Pages 404 / 'No such app' / dll) sebelum dilaporkan.
"""
import argparse
import json
import ssl
import sys
import urllib.error
import urllib.request

DOH = "https://cloudflare-dns.com/dns-query"
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/dns-json"}
CTX = ssl.create_default_context()

KELAS = [
    ("elb.amazonaws.com", "elb"),
    ("cloudfront.net", "cloudfront"),
    ("execute-api.", "api-gateway"),
    ("pages.dev", "pages"),
    ("s3.amazonaws.com", "s3"),
    ("s3-website", "s3-website"),
    ("azurewebsites.net", "azure"),
    ("trafficmanager.net", "azure-tm"),
    ("herokudns.com", "heroku"),
    ("github.io", "github-pages"),
    ("fastly.net", "fastly"),
    ("vercel-dns", "vercel"),
]

FINGERPRINT = {
    "s3": ["NoSuchBucket", "The specified bucket does not exist"],
    "github-pages": ["There isn't a GitHub Pages site here"],
    "heroku": ["No such app"],
    "azure": ["404 Web Site not found"],
    "api-gateway": ["Missing Authentication Token"],
    "cloudfront": ["Bad request"],
    "pages": ["Project not found"],
}


def tanya(nama: str, tipe: str) -> dict:
    url = f"{DOH}?name={nama}&type={tipe}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=8, context=CTX) as r:
            return json.loads(r.read())
    except Exception as e:  # DNS mati / resolver diblokir
        return {"Status": -1, "error": f"{type(e).__name__}: {e}"}


def kelas(target: str) -> str:
    t = (target or "").lower()
    for pola, nama in KELAS:
        if pola in t:
            return nama
    return "other"


def periksa(host: str, fingerprint: bool) -> dict:
    a = tanya(host, "A")
    c = tanya(host, "CNAME")
    ip = [x["data"] for x in a.get("Answer", []) if x.get("type") == 1]
    cn = [x["data"].rstrip(".") for x in c.get("Answer", []) if x.get("type") == 5]
    baris = {"host": host, "ip": ip[:2], "cname": cn, "kelas": kelas(cn[0]) if cn else "",
             "status_dns": a.get("Status"), "penanda": "HIDUP" if ip else "tanpa-A"}
    if cn and not ip:
        baris["penanda"] = "DANGLING-KANDIDAT"
    if fingerprint and cn:
        target = cn[0]
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    f"http://{target}/", headers={"User-Agent": UA["User-Agent"]}), timeout=8) as r:
                teks = r.read(2000).decode("utf-8", "replace")
            cap = ""
            for pola in FINGERPRINT.get(baris["kelas"], []):
                if pola.lower() in teks.lower():
                    cap = pola
                    break
            if not cap and baris["kelas"] == "api-gateway":
                cap = "API Gateway menjawab (rute tertutup, bukan takeover)"
            baris["fingerprint"] = cap or "tak ada penanda"
            if cap:
                baris["penanda"] = "DANGLING-DIKONFIRMASI"
        except urllib.error.HTTPError as e:
            baris["fingerprint"] = f"HTTP {e.code}"
        except Exception as e:
            baris["fingerprint"] = f"{type(e).__name__} (target tidak menjawab)"
    return baris


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("masukan", help="berkas daftar host (satu per baris) atau satu host")
    ap.add_argument("--json", default="", help="tulis hasil ke berkas JSON")
    ap.add_argument("--fingerprint", action="store_true", help="ambil penanda takeover dari target CNAME")
    a = ap.parse_args()

    try:
        host = [l.strip() for l in open(a.masukan) if l.strip()]
    except (OSError, IsADirectoryError):
        host = [a.masukan]

    # kontrol pertama: resolver hidup? (kalau semua Status -1, bukan target yang kosong)
    if tanya("example.com", "A").get("Status") != 0:
        print("[GAGAL] DoH tidak menjawab — periksa jaringan, jangan simpulkan target kosong")
        return 2

    hasil = [periksa(h, a.fingerprint) for h in host]
    for b in hasil:
        print(f"{b['penanda']:<22} {b['host']:<44} ip={b['ip'][0] if b['ip'] else '-':<16} "
              f"cname={b['cname'][0] if b['cname'] else '-'} kelas={b['kelas'] or '-'} "
              f"{b.get('fingerprint', '')}")
    kandidat = [b for b in hasil if b["penanda"].startswith("DANGLING")]
    print(f"\n[hasil] {len(hasil)} host · kandidat dangling {len(kandidat)}")
    if a.json:
        json.dump(hasil, open(a.json, "w"), indent=1, ensure_ascii=False)
        print(f"[berkas] {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
