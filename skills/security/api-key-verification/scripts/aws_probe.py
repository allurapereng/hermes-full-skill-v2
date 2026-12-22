#!/usr/bin/env python3
"""Ukur izin satu kunci AWS yang sudah VALID — read-only.

  python3 aws_probe.py <ACCESS_KEY> <SECRET_KEY> [bucket ...]
Probe berurutan: iam:GetUser, iam:ListUsers, s3:ListAllMyBuckets, lalu ListBucket+GetObject
per nama bucket yang diberikan. 403 = izin kurang (informasi), bukan kegagalan alat.
"""
import hashlib
import re
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

CTX = ssl.create_default_context()
EMPTY = hashlib.sha256(b"").hexdigest()


def tanda_tangan(aks, sk, host, service, region, method, path, body="", qs="", ekstra=None):
    t = datetime.now(timezone.utc)
    amzdate = t.strftime("%Y%m%dT%H%M%SZ")
    datestamp = t.strftime("%Y%m%d")
    hdr = {"host": host, "x-amz-date": amzdate}
    if ekstra:
        hdr.update({k.lower(): v for k, v in ekstra.items()})
    nama = sorted(hdr)
    cheaders = "".join(f"{k}:{hdr[k]}\n" for k in nama)
    signed = ";".join(nama)
    ph = hashlib.sha256(body.encode()).hexdigest()
    creq = f"{method}\n{path}\n{qs}\n{cheaders}\n{signed}\n{ph}"   # query string WAJIB ikut ditandatangani
    scope = f"{datestamp}/{region}/{service}/aws4_request"
    sts = f"AWS4-HMAC-SHA256\n{amzdate}\n{scope}\n{hashlib.sha256(creq.encode()).hexdigest()}"
    k = hmac_key(sk, datestamp, region, service)
    sig = __import__("hmac").new(k, sts.encode(), hashlib.sha256).hexdigest()
    out = dict(hdr)
    out["Authorization"] = (f"AWS4-HMAC-SHA256 Credential={aks}/{scope}, "
                            f"SignedHeaders={signed}, Signature={sig}")
    return out


def hmac_key(sk, datestamp, region, service):
    import hmac
    k = hmac.new(("AWS4" + sk).encode(), datestamp.encode(), hashlib.sha256).digest()
    k = hmac.new(k, region.encode(), hashlib.sha256).digest()
    k = hmac.new(k, service.encode(), hashlib.sha256).digest()
    return hmac.new(k, b"aws4_request", hashlib.sha256).digest()


def panggil(nama, host, service, method, path, body="", qs="", ekstra=None):
    headers = tanda_tangan(host, service, "us-east-1", method, path, body, qs, ekstra)
    url = f"https://{host}{path}" + (f"?{qs}" if qs else "")
    req = urllib.request.Request(url, data=body.encode() if body else None,
                                 headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            teks = r.read(3000).decode("utf-8", "replace")
            print(f"[{nama}] {r.status}")
            for tag in ("UserName", "Arn", "Account", "Bucket", "KeyCount"):
                for m in re.findall(rf"<{tag}>(.*?)</{tag}>", teks)[:5]:
                    print(f"   {tag}: {m[:120]}")
    except urllib.error.HTTPError as e:
        teks = e.read(1500).decode("utf-8", "replace")
        kode = re.search(r"<Code>(.*?)</Code>", teks)
        reg = e.headers.get("x-amz-bucket-region")
        print(f"[{nama}] {e.code} {kode.group(1) if kode else ''}"
              + (f" region-asli={reg}" if reg else ""))
    except Exception as e:
        print(f"[{nama}] galat {type(e).__name__}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    aks, sk = sys.argv[1], sys.argv[2]
    ctype = {"content-type": "application/x-www-form-urlencoded; charset=utf-8"}
    panggil("iam:GetUser", "iam.amazonaws.com", "iam", "POST", "/",
            "Action=GetUser&Version=2010-05-08", ekstra=ctype)
    panggil("iam:ListUsers", "iam.amazonaws.com", "iam", "POST", "/",
            "Action=ListUsers&Version=2010-05-08", ekstra=ctype)
    panggil("s3:ListAllMyBuckets", "s3.amazonaws.com", "s3", "GET", "/",
            ekstra={"x-amz-content-sha256": EMPTY})
    for b in sys.argv[3:]:
        host = f"{b}.s3.us-east-1.amazonaws.com"
        panggil(f"s3:ListBucket {b}", host, "s3", "GET", "/", "",
                "list-type=2&max-keys=5", {"x-amz-content-sha256": EMPTY})
        panggil(f"s3:GetObject {b}/index.html", host, "s3", "GET", "/index.html", "",
                "", {"x-amz-content-sha256": EMPTY})
