#!/usr/bin/env python3
"""Pemeriksa kunci AWS read-only: SigV4 + sts:GetCallerIdentity. stdlib saja, tanpa boto3.

Pakai:
  python3 aws_check.py --daftar aws/daftar.txt            # berkas bergaya 'AWS ACCESS KEY: / AWS SECRET KEY: / AWS REGION:'
  python3 aws_check.py --daftar aws/daftar.txt --pekerja 4 --jeda 0.25
Verdict: VALID / MATI / TERHALANG / GALAT-JARINGAN. Hasil: hasil-aws.jsonl + HASIL-AWS.md.
Tidak mengubah apa pun; nilai penuh tidak pernah masuk laporan (hanya sha8 + akun/ARN).
"""
import argparse
import hashlib
import hmac
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

CTX = ssl.create_default_context()
POLA_REGION = re.compile(r"^[a-z]{2}(-[a-z]+)+-\d{1,2}$")
MATI = {"InvalidClientTokenId", "SignatureDoesNotMatch", "UnauthorizedSSOTokenError",
        "ExpiredToken", "InvalidAccessKeyId", "TokenRefreshRequired"}


def sidik(s):
    return hashlib.sha256(s.encode()).hexdigest()[:8]


def region_sah(r):
    r = (r or "").strip()
    return r if r and POLA_REGION.match(r) else "us-east-1"


def tanda_tangan(aks, sk, region):
    host = f"sts.{region}.amazonaws.com"
    body = "Action=GetCallerIdentity&Version=2011-06-15"
    t = datetime.now(timezone.utc)
    amzdate = t.strftime("%Y%m%dT%H%M%SZ")
    datestamp = t.strftime("%Y%m%d")
    ctype = "application/x-www-form-urlencoded; charset=utf-8"
    payload_hash = hashlib.sha256(body.encode()).hexdigest()
    cheaders = f"content-type:{ctype}\nhost:{host}\nx-amz-date:{amzdate}\n"
    signed = "content-type;host;x-amz-date"
    creq = f"POST\n/\n\n{cheaders}\n{signed}\n{payload_hash}"
    scope = f"{datestamp}/{region}/sts/aws4_request"
    sts = f"AWS4-HMAC-SHA256\n{amzdate}\n{scope}\n{hashlib.sha256(creq.encode()).hexdigest()}"
    k = hmac.new(("AWS4" + sk).encode(), datestamp.encode(), hashlib.sha256).digest()
    k = hmac.new(k, region.encode(), hashlib.sha256).digest()
    k = hmac.new(k, b"sts", hashlib.sha256).digest()
    k = hmac.new(k, b"aws4_request", hashlib.sha256).digest()
    sig = hmac.new(k, sts.encode(), hashlib.sha256).hexdigest()
    auth = (f"AWS4-HMAC-SHA256 Credential={aks}/{scope}, "
            f"SignedHeaders={signed}, Signature={sig}")
    return host, body, {"Host": host, "Content-Type": ctype,
                        "X-Amz-Date": amzdate, "Authorization": auth}


def uji(satu):
    aks, sk, region, asal = satu["aks"], satu["sk"], satu["region"], satu["asal"]
    hasil = {"aks": aks, "sidik_aks": sidik(aks), "sidik_sk": sidik(sk),
             "region": region, "asal": asal}
    urutan = [region, "us-east-1"] if region != "us-east-1" else [region]
    for reg in urutan:
        host, body, headers = tanda_tangan(aks, sk, reg)
        req = urllib.request.Request(f"https://{host}/", data=body.encode(),
                                     headers=headers, method="POST")
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
                teks = r.read(4000).decode("utf-8", "replace")
                hasil.update({"ms": int((time.time() - t0) * 1000), "status": r.status,
                              "verdict": "VALID", "region_uji": reg})
                for tag, kunci in (("Account", "akun"), ("Arn", "arn")):
                    m = re.search(rf"<{tag}>(.*?)</{tag}>", teks)
                    hasil[kunci] = m.group(1) if m else None
                return hasil
        except urllib.error.HTTPError as e:
            teks = e.read(4000).decode("utf-8", "replace")
            m = re.search(r"<Code>(.*?)</Code>", teks)
            kode = m.group(1) if m else ""
            hasil.update({"status": e.code, "kode": kode,
                          "ms": int((time.time() - t0) * 1000), "region_uji": reg})
            if kode in MATI:
                hasil["verdict"] = "MATI"
                return hasil
            if e.code == 403:
                hasil["verdict"] = "TERHALANG"
                return hasil
            hasil["verdict"] = f"GALAT-{e.code}"
            return hasil
        except Exception as e:
            hasil.update({"status": None, "kode": type(e).__name__,
                          "ms": int((time.time() - t0) * 1000),
                          "region_uji": reg, "verdict": "GALAT-JARINGAN"})
    return hasil


def baca(p):
    blok, cur = [], {}
    for baris in open(p, encoding="utf-8", errors="replace"):
        b = baris.strip()
        up = b.upper()
        if up.startswith(("AWS ACCESS KEY", "ACCESS KEY")):
            if cur.get("aks"):
                blok.append(cur)
            cur = {"aks": b.split(":", 1)[1].strip() if ":" in b else b.split()[-1]}
        elif up.startswith(("AWS SECRET KEY", "SECRET KEY")):
            cur["sk"] = b.split(":", 1)[1].strip() if ":" in b else b.split()[-1]
        elif up.startswith(("AWS REGION", "REGION")):
            cur["region"] = region_sah(b.split(":", 1)[1].strip() if ":" in b else b.split()[-1])
    if cur.get("aks"):
        blok.append(cur)
    keluar, lihat = [], set()
    for x in blok:
        if not x.get("sk"):
            continue
        pasangan = (x["aks"], x["sk"])
        if pasangan in lihat:
            continue
        lihat.add(pasangan)
        x["region"] = region_sah(x.get("region"))
        x["asal"] = p
        keluar.append(x)
    return keluar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--daftar", required=True)
    ap.add_argument("--pekerja", type=int, default=4)
    ap.add_argument("--jeda", type=float, default=0.25)
    ap.add_argument("--keluar", default="hasil-aws")
    a = ap.parse_args()
    os.makedirs(a.keluar, exist_ok=True)
    daftar = baca(a.daftar)
    print(f"[baca] {len(daftar)} pasangan unik", flush=True)

    def kerja(x):
        time.sleep(a.jeda * (hash(x["aks"]) % 10) / 10)
        return uji(x)

    hasil = []
    with ThreadPoolExecutor(max_workers=a.pekerja) as ex:
        for i, h in enumerate(ex.map(kerja, daftar), 1):
            hasil.append(h)
            print(f"[{i}/{len(daftar)}] {h['verdict']:<14} {h['sidik_aks']} "
                  f"{h.get('kode', '')} {h.get('akun', '')}", flush=True)

    with open(os.path.join(a.keluar, "hasil-aws.jsonl"), "w", encoding="utf-8") as f:
        for h in hasil:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    md = os.path.join(a.keluar, "HASIL-AWS.md")
    hidup = [h for h in hasil if h["verdict"] == "VALID"]
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# Cek kunci AWS — {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC\n\n")
        f.write(f"Diperiksa {len(hasil)} · VALID {len(hidup)}\n\n"
                "| no | verdict | kode | akun | ARN | key sha8 | region | ms |\n"
                "|---|---|---|---|---|---|---|---|\n")
        for i, h in enumerate(hasil, 1):
            f.write(f"| {i} | {h['verdict']} | {h.get('kode', '')} | {h.get('akun', '')} | "
                    f"{h.get('arn', '')} | {h['sidik_aks']} | {h['region_uji']} | {h.get('ms', '')} |\n")
    print(f"\n[selesai] VALID {len(hidup)}/{len(hasil)} · {md}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
