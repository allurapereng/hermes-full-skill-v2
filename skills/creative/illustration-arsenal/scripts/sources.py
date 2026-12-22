#!/usr/bin/env python3
"""sources.py — ambil aset ilustrasi/ikon dari sumber GRATIS yang sudah diverifikasi.

Semua via urllib (stdlib), tanpa dependensi. Sumber + lisensi:
  iconify  api.iconify.design   -> 200k+ ikon, 289 set (MIT/Apache/CC BY 4.0 per set)
  openmoji cdn.jsdelivr.net     -> emoji SVG warna/hitam (CC BY-SA 4.0)
  undraw   undraw.co/api/search -> ilustrasi vektor (lisensi bebas, tanpa atribusi)
  svgrepo  svgrepo.com/download -> katalog ikon (lisensi per-ikon, cek halaman)

subperintah:
    python3 sources.py iconify search "rocket"
    python3 sources.py iconify get mdi/rocket icon.svg
    python3 sources.py openmoji 1F680 emoji.svg
    python3 sources.py undraw search "team"
    python3 sources.py undraw get "<media-url dari search>" team.svg
    python3 sources.py svgrepo 207200/pattern pattern.svg
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) hermes-illustration-arsenal/1.0"


def get(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def save(data: bytes, path: str) -> int:
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def iconify_search(q: str, limit: int = 24):
    url = f"https://api.iconify.design/search?query={urllib.parse.quote(q)}&limit={limit}"
    return json.loads(get(url).decode())


def main() -> int:
    ap = argparse.ArgumentParser(description="Ambil aset dari sumber gratis terverifikasi")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ic = sub.add_parser("iconify")
    ic.add_argument("action", choices=["search", "get"])
    ic.add_argument("arg", help="query (search) atau PREFIX/NAME (get)")
    ic.add_argument("out", nargs="?", help="berkas keluaran untuk get")
    ic.add_argument("--limit", type=int, default=24)

    om = sub.add_parser("openmoji")
    om.add_argument("codepoint", help="mis. 1F680 (hex codepoint)")
    om.add_argument("out")
    om.add_argument("--style", default="color", choices=["color", "black"])

    ud = sub.add_parser("undraw")
    ud.add_argument("action", choices=["search", "get"])
    ud.add_argument("arg")
    ud.add_argument("out", nargs="?")

    sv = sub.add_parser("svgrepo")
    sv.add_argument("idslug", help="mis. 207200/pattern")
    sv.add_argument("out")

    a = ap.parse_args()

    if a.cmd == "iconify":
        if a.action == "search":
            d = iconify_search(a.arg, a.limit)
            for name in d.get("icons", []):
                print(name)
            print(f"# total={d.get('total')} set={len(d.get('collections') or {})}", file=sys.stderr)
        else:
            # ikon berwarna: pakai 'color' bila set colored; default currentColor.
            prefix, _, name = a.arg.partition("/")
            url = f"https://api.iconify.design/{prefix}/{name}.svg?color=default"
            n = save(get(url), a.out)
            print(f"iconify {a.arg} -> {a.out} ({n} B)")

    elif a.cmd == "openmoji":
        cp = a.codepoint.upper()
        url = f"https://cdn.jsdelivr.net/gh/hfg-gmuend/openmoji/{a.style}/svg/{cp}.svg"
        n = save(get(url), a.out)
        print(f"openmoji {cp} ({a.style}) -> {a.out} ({n} B)")

    elif a.cmd == "undraw":
        if a.action == "search":
            d = json.loads(get(f"https://undraw.co/api/search?q={urllib.parse.quote(a.arg)}").decode())
            for x in d.get("results", []):
                print(f"{x.get('title')}  ->  {x.get('media')}")
        else:
            n = save(get(a.arg), a.out)
            print(f"undraw -> {a.out} ({n} B)")

    elif a.cmd == "svgrepo":
        url = f"https://www.svgrepo.com/download/{a.idslug}.svg"
        n = save(get(url), a.out)
        print(f"svgrepo {a.idslug} -> {a.out} ({n} B)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
