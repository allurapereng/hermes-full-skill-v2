#!/usr/bin/env python3
"""tarik.py — tarik satu URL lewat RANTAI sumber sampai dapat, simpan mentah + sha256.

Pakai: python3 tarik.py <url> [--keluar DIR]
"""
import argparse, hashlib, json, os, subprocess, time, urllib.parse, urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}


def ambil(url, timeout=25):
    r = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(r, timeout=timeout).read()


def rantai(url):
    u = urllib.parse.quote(url, safe="")
    return [
        ("langsung", url),
        ("jina", f"https://r.jina.ai/{url}"),
        # web.archive.org/newest/ TIDAK ADA (404); pakai /web/2/ (redirect ke snapshot terdekat)
        ("arsip", f"https://web.archive.org/web/2/{url}"),
        ("arsip-http", f"https://web.archive.org/web/2/http://{url.split('://',1)[-1]}"),
    ]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("url")
    a.add_argument("--keluar", default="")
    g = a.parse_args()
    keluar = Path(g.keluar or os.path.expanduser("~/arsip/" + urllib.parse.urlsplit(g.url).netloc))
    keluar.mkdir(parents=True, exist_ok=True)
    for nama, j in rantai(g.url):
        try:
            data = ambil(j)
            f = keluar / (hashlib.sha256(g.url.encode()).hexdigest()[:12] + "." + nama + ".bin")
            f.write_bytes(data)
            print(json.dumps({"rung": nama, "ok": True, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "berkas": str(f)}))
            return
        except Exception as e:
            print(json.dumps({"rung": nama, "ok": False, "err": str(e)[:90]}))
            time.sleep(1.5)
    print(json.dumps({"ok": False, "catatan": "semua rung gagal — pakai browser/proxy"}))


if __name__ == "__main__":
    main()
