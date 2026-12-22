#!/usr/bin/env python3
"""feed_harvest.py — panen kandidat berita dari RSS/Atom/JSON (stdlib saja).

Tanpa feedparser: RSS 2.0, RSS 1.0 (RDF), Atom, dan JSON Feed 1.x diparse
dengan xml.etree / json. Tiap kandidat membawa **stempel waktu UTC** dan waktu
lokal (WIB, UTC+7) karena judul tanpa tanggal bukan berita, itu topik.

Pemakaian:
  feed_harvest.py --uji feeds.txt                    # kesehatan tiap feed
  feed_harvest.py --daftar feeds.txt --jam 24 --cari "gempa|flood"
  feed_harvest.py --feed https://www.theguardian.com/world/rss --json
  feed_harvest.py --daftar feeds.txt --out kandidat.jsonl --maks 200

Format berkas daftar: satu URL per baris, baris '#' diabaikan.
Keluaran JSONL: {"judul","url","sumber","waktu_utc","waktu_wib","ringkas"}.
"""
from __future__ import annotations

import argparse
import email.utils
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0 Safari/537.36")
WIB = timezone(timedelta(hours=7))
NS = {"atom": "http://www.w3.org/2005/Atom",
      "dc": "http://purl.org/dc/elements/1.1/",
      "content": "http://purl.org/rss/1.0/modules/content/",
      "media": "http://search.yahoo.com/mrss/"}


def ambil(url: str, ulang: int = 2, jeda: float = 2.0) -> tuple[int, bytes, str]:
    """Ambil URL dengan UA browser. Kembalikan (status, isi, galat)."""
    for percobaan in range(ulang + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                       "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, r.read(), ""
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and percobaan < ulang:
                time.sleep(jeda * (percobaan + 1))
                continue
            return e.code, b"", f"HTTP {e.code}"
        except Exception as e:
            if percobaan < ulang:
                time.sleep(jeda * (percobaan + 1))
                continue
            return 0, b"", f"{type(e).__name__}: {e}"
    return 0, b"", "gagal"


def ke_utc(teks: str) -> datetime | None:
    if not teks:
        return None
    teks = teks.strip()
    try:                                   # RFC 822 (RSS)
        d = email.utils.parsedate_to_datetime(teks)
        if d:
            return d.astimezone(timezone.utc)
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%f%z",
                "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            d = datetime.strptime(teks.replace("Z", "+0000"), fmt)
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return d.astimezone(timezone.utc)
        except ValueError:
            continue
    return None


def bersih(teks: str | None) -> str:
    if not teks:
        return ""
    teks = re.sub(r"<[^>]+>", " ", teks)
    teks = re.sub(r"&[a-z]+;", " ", teks)
    return re.sub(r"\s+", " ", teks).strip()


def parse_xml(isi: bytes, sumber: str) -> list[dict]:
    akar = ET.fromstring(isi)
    hasil = []

    # RSS 2.0
    for it in akar.iter("item"):
        judul = bersih(it.findtext("title"))
        tautan = (it.findtext("link") or "").strip()
        waktu = ke_utc(it.findtext("pubDate") or it.findtext("dc:date", namespaces=NS) or "")
        ringkas = bersih(it.findtext("description") or
                         it.findtext("content:encoded", namespaces=NS))
        if judul:
            hasil.append({"judul": judul, "url": tautan, "sumber": sumber,
                          "waktu": waktu, "ringkas": ringkas[:240]})

    # Atom
    for it in akar.iter("{http://www.w3.org/2005/Atom}entry"):
        judul = bersih(it.findtext("{http://www.w3.org/2005/Atom}title"))
        tautan = ""
        for l in it.findall("{http://www.w3.org/2005/Atom}link"):
            if l.get("rel") in (None, "alternate"):
                tautan = l.get("href", "")
                break
        waktu = ke_utc(it.findtext("{http://www.w3.org/2005/Atom}updated") or
                       it.findtext("{http://www.w3.org/2005/Atom}published") or "")
        ringkas = bersih(it.findtext("{http://www.w3.org/2005/Atom}summary"))
        if judul:
            hasil.append({"judul": judul, "url": tautan, "sumber": sumber,
                          "waktu": waktu, "ringkas": ringkas[:240]})
    return hasil


def parse_json(isi: bytes, sumber: str) -> list[dict]:
    d = json.loads(isi.decode("utf-8", "replace"))
    item = []
    if isinstance(d, dict):
        item = d.get("items") or d.get("data") or d.get("posts") or []
    elif isinstance(d, list):
        item = d
    hasil = []
    for it in item:
        if not isinstance(it, dict):
            continue
        judul = bersih(it.get("title") or it.get("headline") or it.get("name"))
        tautan = it.get("url") or it.get("link") or it.get("permalink") or ""
        waktu = ke_utc(it.get("date_published") or it.get("published") or
                       it.get("date") or it.get("created_at") or "")
        ringkas = bersih(it.get("summary") or it.get("content_text") or
                         it.get("description") or it.get("content_html"))
        if judul:
            hasil.append({"judul": judul, "url": tautan, "sumber": sumber,
                          "waktu": waktu, "ringkas": ringkas[:240]})
    return hasil


def panen(url: str) -> tuple[list[dict], str]:
    status, isi, galat = ambil(url)
    if galat:
        return [], galat
    sumber = re.sub(r"^https?://", "", url).split("/")[0]
    try:
        if isi.lstrip()[:1] in (b"{", b"["):
            return parse_json(isi, sumber), ""
        return parse_xml(isi, sumber), ""
    except Exception as e:
        return [], f"parse: {type(e).__name__}: {e}"


def main() -> int:
    ap = argparse.ArgumentParser(description="Panen kandidat berita dari feed.")
    ap.add_argument("--feed", action="append", default=[], help="URL feed (boleh berulang)")
    ap.add_argument("--daftar", help="berkas berisi satu URL per baris")
    ap.add_argument("--jam", type=float, default=0, help="hanya N jam terakhir (0 = semua)")
    ap.add_argument("--cari", help="regex yang harus ada di judul/ringkas")
    ap.add_argument("--maks", type=int, default=60)
    ap.add_argument("--uji", action="store_true", help="kesehatan tiap feed")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", help="tulis JSONL ke berkas")
    a = ap.parse_args()

    url_daftar = list(a.feed)
    if a.daftar:
        with open(a.daftar, encoding="utf-8") as f:
            for baris in f:
                baris = baris.strip()
                if baris and not baris.startswith("#"):
                    url_daftar.append(baris)
    if not url_daftar:
        ap.error("butuh --feed atau --daftar")

    semua, kesehatan = [], []
    for url in url_daftar:
        t0 = time.time()
        item, galat = panen(url)
        terbaru = max((i["waktu"] for i in item if i["waktu"]), default=None)
        kesehatan.append({"feed": url, "item": len(item), "galat": galat,
                          "terbaru": terbaru.isoformat() if terbaru else None,
                          "detik": round(time.time() - t0, 2)})
        if a.uji:
            tanda = "OK " if item else "GAGAL"
            print(f"{tanda} {url[:60]:60s} {len(item):4d} item"
                  f" terbaru={terbaru.isoformat()[:16] if terbaru else '-'}"
                  f" {galat}")
            continue
        semua.extend(item)

    if a.uji:
        baik = sum(1 for k in kesehatan if k["item"])
        print(f"\n{baik}/{len(kesehatan)} feed sehat")
        return 0

    batas = datetime.now(timezone.utc) - timedelta(hours=a.jam) if a.jam else None
    pola = re.compile(a.cari, re.I) if a.cari else None
    terpilih = []
    for i in semua:
        if batas and (not i["waktu"] or i["waktu"] < batas):
            continue
        if pola and not (pola.search(i["judul"]) or pola.search(i["ringkas"])):
            continue
        terpilih.append(i)
    terpilih.sort(key=lambda x: x["waktu"] or datetime.min.replace(tzinfo=timezone.utc),
                  reverse=True)
    terpilih = terpilih[:a.maks]

    keluaran = []
    for i in terpilih:
        w = i["waktu"]
        keluaran.append({
            "judul": i["judul"],
            "url": i["url"],
            "sumber": i["sumber"],
            "waktu_utc": w.strftime("%Y-%m-%d %H:%M") if w else "",
            "waktu_wib": w.astimezone(WIB).strftime("%Y-%m-%d %H:%M") if w else "",
            "ringkas": i["ringkas"],
        })

    if a.json:
        print(json.dumps(keluaran, ensure_ascii=False, indent=1))
    else:
        print(f"{len(terpilih)} kandidat dari {len(url_daftar)} feed")
        for k in keluaran:
            print(f"{k['waktu_wib'] or '   -   '} WIB | {k['sumber'][:22]:22s} | {k['judul'][:88]}")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            for k in keluaran:
                f.write(json.dumps(k, ensure_ascii=False) + "\n")
        print(f"-> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
