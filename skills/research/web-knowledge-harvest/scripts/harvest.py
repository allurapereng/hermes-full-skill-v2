#!/usr/bin/env python3
"""harvest.py — panen pengetahuan baru dari sumber terbuka, dengan kesehatan per sumber.

Sumber yang dipakai (semua diuji dari VPS ini):
  arxiv      Atom API, kategori cs.CR (keamanan), urut terbaru
  kev        CISA Known Exploited Vulnerabilities (JSON, 1,9 MB)
  ghsa       GitHub Security Advisories (api.github.com/advisories)
  oss-sec    seclists.org RSS
  full-disclosure  seclists.org RSS
  cisa-rss   CISA advisories (butuh UA browser; curl default 403)
  p0         Project Zero blog (Atom)
  tob        Trail of Bits blog (RSS)
  exploitdb  Exploit-DB DataTables JSON (butuh X-Requested-With + ikuti redirect)
  osv        OSV.dev lookup satu paket (bukan feed; mode --osv nama:ekosistem)

Aturan yang dipelajari di lapangan:
  · SELALU ikuti redirect: arxiv http->https 301, blogspot 302, tob 301.
    Tanpa redirect, tiga sumber sehat tampak "mati".
  · api.github.com/advisories bisa 200 hari ini dan 403 (rate limit) besok —
    dicatat sebagai kesehatan, bukan dianggap rusak.
  · Dedup by sha256(judul|url); state disimpan supaya barang lama tidak muncul lagi.

Pemakaian:
  harvest.py --uji                          kesehatan semua sumber
  harvest.py --sumber kev,arxiv --sejak 14 --out baru.jsonl
  harvest.py --osv lodash:npm               lookup satu paket di OSV
  harvest.py --json --maks 20
"""
from __future__ import annotations

import argparse
import email.utils
import gzip
import hashlib
import json
import os
import re
import sys
import time
import http.cookiejar
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0 Safari/537.36")
STATE = os.path.expanduser("~/.hermes/state/harvest-seen.json")


# Satu cookie jar untuk seluruh proses: Exploit-DB (Sucuri + Laravel) membalas
# 500 pada permintaan pertama lalu memberi cookie; tanpa jar, semua permintaan
# berikutnya juga 500.
_JAR = http.cookiejar.CookieJar()
_OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_JAR))


def ambil(url: str, data: bytes | None = None, kepala: dict | None = None,
          ulang: int = 2) -> tuple[int, bytes, str]:
    h = {"User-Agent": UA, "Accept": "*/*"}
    h.update(kepala or {})
    for i in range(ulang + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with _OPENER.open(req, timeout=25) as r:
                isi = r.read()
                if r.headers.get("Content-Encoding") == "gzip" or url.endswith(".gz"):
                    try:
                        isi = gzip.decompress(isi)
                    except OSError:
                        pass
                return r.status, isi, ""
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and i < ulang:
                time.sleep(3 * (i + 1))
                continue
            return e.code, b"", f"HTTP {e.code}"
        except Exception as e:
            if i < ulang:
                time.sleep(2 * (i + 1))
                continue
            return 0, b"", f"{type(e).__name__}: {e}"
    return 0, b"", "gagal"


def iso(d: datetime | None) -> str:
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%MZ") if d else ""


def parse_tanggal(t: str) -> datetime | None:
    if not t:
        return None
    try:
        d = email.utils.parsedate_to_datetime(t)
        if d:
            return d.astimezone(timezone.utc)
    except Exception:
        pass
    for f in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S.%f%z"):
        try:
            d = datetime.strptime(t.replace("Z", "+0000"), f)
            return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
        except ValueError:
            continue
    return None


def bersih(t: str | None, n: int = 240) -> str:
    if not t:
        return ""
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"&[a-z]+;", " ", t)
    return re.sub(r"\s+", " ", t).strip()[:n]


# ------------------------------------------------------------------ sumber
def s_arxiv() -> list[dict]:
    url = ("https://export.arxiv.org/api/query?search_query=cat:cs.CR"
           "&sortBy=submittedDate&sortOrder=descending&max_results=15")
    st, isi, g = ambil(url)
    if g:
        raise RuntimeError(g)
    akar = ET.fromstring(isi)
    out = []
    for e in akar.iter("{http://www.w3.org/2005/Atom}entry"):
        out.append({
            "judul": bersih(e.findtext("{http://www.w3.org/2005/Atom}title")),
            "url": (e.findtext("{http://www.w3.org/2005/Atom}id") or "").strip(),
            "waktu": parse_tanggal(e.findtext("{http://www.w3.org/2005/Atom}published") or ""),
            "ringkas": bersih(e.findtext("{http://www.w3.org/2005/Atom}summary")),
            "jenis": "paper",
        })
    return out


def s_kev() -> list[dict]:
    st, isi, g = ambil("https://www.cisa.gov/sites/default/files/feeds/"
                       "known_exploited_vulnerabilities.json")
    if g:
        raise RuntimeError(g)
    d = json.loads(isi)
    vuln = sorted(d.get("vulnerabilities", []), key=lambda v: v.get("dateAdded", ""), reverse=True)
    return [{
        "judul": f"{v.get('cveID')} · {v.get('vendorProject')} {v.get('product')}: {v.get('vulnerabilityName')}",
        "url": f"https://nvd.nist.gov/vuln/detail/{v.get('cveID')}",
        "waktu": parse_tanggal(v.get("dateAdded", "")),
        "ringkas": bersih(v.get("shortDescription")),
        "jenis": "kev",
    } for v in vuln[:40]]


def s_ghsa() -> list[dict]:
    st, isi, g = ambil("https://api.github.com/advisories?per_page=30",
                       kepala={"Accept": "application/vnd.github+json"})
    if g:
        raise RuntimeError(g)
    out = []
    for a in json.loads(isi):
        out.append({
            "judul": f"{a.get('ghsa_id')} · {a.get('summary')}",
            "url": a.get("html_url", ""),
            "waktu": parse_tanggal(a.get("published_at", "")),
            "ringkas": bersih((a.get("description") or "")[:300]),
            "jenis": "advisory",
        })
    return out


def _rss(url: str, jenis: str) -> list[dict]:
    st, isi, g = ambil(url)
    if g:
        raise RuntimeError(g)
    akar = ET.fromstring(isi)
    out = []
    for it in akar.iter("item"):
        out.append({"judul": bersih(it.findtext("title")),
                    "url": (it.findtext("link") or "").strip(),
                    "waktu": parse_tanggal(it.findtext("pubDate") or ""),
                    "ringkas": bersih(it.findtext("description")), "jenis": jenis})
    for it in akar.iter("{http://www.w3.org/2005/Atom}entry"):
        tautan = ""
        for l in it.findall("{http://www.w3.org/2005/Atom}link"):
            if l.get("rel") in (None, "alternate"):
                tautan = l.get("href", "")
                break
        out.append({"judul": bersih(it.findtext("{http://www.w3.org/2005/Atom}title")),
                    "url": tautan,
                    "waktu": parse_tanggal(it.findtext("{http://www.w3.org/2005/Atom}updated")
                                           or it.findtext("{http://www.w3.org/2005/Atom}published") or ""),
                    "ringkas": bersih(it.findtext("{http://www.w3.org/2005/Atom}summary")),
                    "jenis": jenis})
    return out


def s_exploitdb() -> list[dict]:
    """Exploit-DB via curl: urllib (HTTP/1.1) selalu 500 di balik Sucuri,
    curl (HTTP/2) 200 dengan URL+header yang sama — jadi pakai curl bila ada."""
    import shutil
    import subprocess

    url = ("https://www.exploit-db.com/search?draw=1&start=0&length=25"
           "&order%5B0%5D%5Bcolumn%5D=0&order%5B0%5D%5Bdir%5D=desc")
    isi = b""
    for percobaan in range(2):
        if shutil.which("curl"):
            p = subprocess.run(["curl", "-sL", "--max-time", "25", "-A", UA,
                                "-H", "X-Requested-With: XMLHttpRequest", url],
                               capture_output=True)
            if p.returncode != 0:
                raise RuntimeError(f"curl rc={p.returncode} "
                                   f"{p.stderr.decode('utf-8', 'replace')[:80]}")
            isi = p.stdout
        else:
            st, isi, g = ambil(url, kepala={"X-Requested-With": "XMLHttpRequest"})
            if g:
                raise RuntimeError(g)
        if b'"recordsTotal"' in isi:
            break
        # {"message": "Server Error"} = DIBATASI, bukan mati: jeda lalu ulang
        time.sleep(5)
    if b'"recordsTotal"' not in isi:
        raise RuntimeError("DIBATASI: 'Server Error' dari Exploit-DB "
                           "(batas per-IP setelah beberapa permintaan cepat; "
                           "tunggu beberapa menit, jangan ubah UA/IP)")
    d = json.loads(isi)
    out = []
    for row in d.get("data", []):
        idn = row.get("id")
        desc = row.get("description") or []
        judul = desc[1] if isinstance(desc, list) and len(desc) > 1 else str(idn)
        out.append({"judul": f"EDB-{idn} · {judul}",
                    "url": f"https://www.exploit-db.com/exploits/{idn}",
                    "waktu": parse_tanggal(str(row.get("date_published") or "")),
                    "ringkas": f"{row.get('type_id','')} · {row.get('platform_id','')}",
                    "jenis": "exploit"})
    return out


SUMBER = {
    "arxiv": s_arxiv,
    "kev": s_kev,
    "ghsa": s_ghsa,
    "oss-sec": lambda: _rss("https://seclists.org/rss/oss-sec.rss", "mailing-list"),
    "full-disclosure": lambda: _rss("https://seclists.org/rss/fulldisclosure.rss", "mailing-list"),
    "cisa-rss": lambda: _rss("https://www.cisa.gov/cybersecurity-advisories/all.xml", "advisory"),
    "p0": lambda: _rss("https://googleprojectzero.blogspot.com/feeds/posts/default", "research"),
    "tob": lambda: _rss("https://blog.trailofbits.com/feed/", "research"),
    "exploitdb": s_exploitdb,
}


def osv(paket: str) -> dict:
    nama, _, eko = paket.partition(":")
    body = json.dumps({"package": {"name": nama, "ecosystem": eko or "npm"}}).encode()
    st, isi, g = ambil("https://api.osv.dev/v1/query", data=body,
                       kepala={"Content-Type": "application/json"})
    if g:
        raise RuntimeError(g)
    d = json.loads(isi)
    return {"paket": paket, "jumlah": len(d.get("vulns", [])),
            "contoh": [v.get("id") for v in d.get("vulns", [])][:10]}


def muat_state() -> dict:
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE, encoding="utf-8"))
        except Exception:
            pass
    return {"hash": []}


def simpan_state(s: dict) -> None:
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump({"hash": s["hash"][-20000:]}, f)


def main() -> int:
    ap = argparse.ArgumentParser(description="Panen pengetahuan baru (multi-sumber).")
    ap.add_argument("--sumber", default=",".join(SUMBER))
    ap.add_argument("--uji", action="store_true")
    ap.add_argument("--sejak", type=float, default=0, help="hanya N hari terakhir")
    ap.add_argument("--maks", type=int, default=40)
    ap.add_argument("--osv", help="lookup paket, mis. lodash:npm")
    ap.add_argument("--baru", action="store_true", help="hanya yang belum pernah terlihat")
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.osv:
        print(json.dumps(osv(a.osv), ensure_ascii=False, indent=1))
        return 0

    daftar = [x.strip() for x in a.sumber.split(",") if x.strip() in SUMBER]
    if not daftar:
        raise SystemExit(f"sumber tidak dikenal; pilih: {', '.join(SUMBER)}")

    state = muat_state()
    terlihat = set(state.get("hash", []))
    semua, kesehatan = [], []
    for nama in daftar:
        t0 = time.time()
        try:
            item = SUMBER[nama]()
            galat = ""
        except Exception as e:
            item, galat = [], f"{type(e).__name__}: {e}"
        terbaru = max((i["waktu"] for i in item if i["waktu"]), default=None)
        kesehatan.append({"sumber": nama, "item": len(item), "galat": galat,
                          "terbaru": iso(terbaru), "detik": round(time.time() - t0, 2)})
        for i in item:
            i["sumber"] = nama
            i["hash"] = hashlib.sha256(
                (i["judul"] + "|" + i["url"]).encode()).hexdigest()[:16]
            i["waktu_iso"] = iso(i["waktu"])
            i.pop("waktu", None)
            semua.append(i)
        if a.uji:
            tanda = ("OK " if item else
                     "BATAS" if "DIBATASI" in galat else "GAGAL")
            print(f"{tanda} {nama:16s} {len(item):4d} item · terbaru {iso(terbaru) or '-'} "
                  f"· {kesehatan[-1]['detik']}s {galat}")

    if a.uji:
        baik = sum(1 for k in kesehatan if k["item"])
        print(f"\n{baik}/{len(kesehatan)} sumber sehat")
        return 0

    batas = (datetime.now(timezone.utc) - timedelta(days=a.sejak)) if a.sejak else None
    pilih = []
    for i in semua:
        if batas and (not i["waktu_iso"] or i["waktu_iso"] < iso(batas)):
            continue
        if a.baru and i["hash"] in terlihat:
            continue
        pilih.append(i)
    pilih.sort(key=lambda x: x["waktu_iso"], reverse=True)
    pilih = pilih[:a.maks]

    if a.json:
        print(json.dumps(pilih, ensure_ascii=False, indent=1))
    else:
        print(f"{len(pilih)} item ({len(semua)} mentah, {len(terlihat)} sudah pernah dilihat)")
        for i in pilih:
            print(f"{i['waktu_iso'][:16] or '       -        '} | {i['sumber']:14s} | "
                  f"{i['judul'][:86]}")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            for i in pilih:
                f.write(json.dumps(i, ensure_ascii=False) + "\n")
        print(f"-> {a.out}")
    state["hash"] = list(terlihat | {i["hash"] for i in pilih})
    simpan_state(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
