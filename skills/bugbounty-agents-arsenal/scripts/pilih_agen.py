#!/usr/bin/env python3
"""Pemilih persona Bug-Bounty-Agents untuk mesin kita.

Pemakaian:
  python3 pilih_agen.py "cari IDOR di API GraphQL"     # cari dari kata kunci
  python3 pilih_agen.py --phase web --risk safe        # saring per phase/tier
  python3 pilih_agen.py --semua                        # daftar semua 43 agen
  python3 pilih_agen.py --peta                         # ringkasan phase/tier

Katalog dibaca dari references/AGENTS-index.md (43 baris: agen|phase|ATT&CK|risk|deskripsi).
"""
from __future__ import annotations

import argparse
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KATALOG = os.path.join(BASE, "references", "AGENTS-index.md")
AGEN_DIR = os.path.join(BASE, "references", "agents")

KATALIS = {
    "api": ("api", "graphql", "rest", "endpoint", "idor", "bola", "authz", "payment", "webhook"),
    "web": ("xss", "csrf", "sqli", "ssrf", "cors", "redirect", "upload", "template", "web app", "halaman"),
    "recon": ("recon", "subdomain", "dns", "asset", "surface", "enumerasi", "scope"),
    "intel": ("osint", "leak", "bocor", "email", "username", "data publik", "kebocoran"),
    "exploit": ("exploit", "rce", "poc", "payload", "jwt", "crypto", "reverse", "chain", "bypass"),
    "defense": ("deteksi", "detection", "forensik", "incident", "blue", "log"),
    "report": ("laporan", "report", "write-up", "severity", "cvss", "submit"),
    "meta": ("rencana", "plan", "threat model", "strategi", "orkestrasi", "swarm"),
    "mobile": ("android", "ios", "apk", "mobile"),
    "cloud": ("aws", "cloud", "s3", "iam", "k8s", "container"),
    "infra": ("privesc", "privilege", "credential", "ad", "domain controller"),
}


def baca() -> list[dict]:
    out = []
    for baris in open(KATALOG, encoding="utf-8", errors="ignore"):
        if not baris.startswith("| `"):
            continue
        kol = [c.strip() for c in baris.strip().strip("|").split("|")]
        if len(kol) < 5:
            continue
        nama = kol[0].strip("`")
        berkas = os.path.join(AGEN_DIR, f"{nama}.md")
        out.append({"nama": nama, "phase": kol[1], "attack": kol[2], "risk": kol[3],
                    "deskripsi": kol[4], "ada": os.path.exists(berkas), "berkas": berkas})
    return out


def fase_dari(teks: str) -> list[str]:
    t = (teks or "").lower()
    fase = []
    for f, kata in KATALIS.items():
        if any(k in t for k in kata):
            fase.append(f)
    return fase


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("tugas", nargs="*", help="deskripsi tugas (kata kunci)")
    p.add_argument("--phase")
    p.add_argument("--risk", choices=["safe", "active", "intrusive"])
    p.add_argument("--semua", action="store_true")
    p.add_argument("--peta", action="store_true")
    a = p.parse_args()

    agen = baca()
    if a.peta:
        from collections import Counter
        print(f"  total agen: {len(agen)} | berkas ada: {sum(1 for x in agen if x['ada'])}")
        print("  phase:", dict(Counter(x["phase"] for x in agen)))
        print("  risk :", dict(Counter(x["risk"] for x in agen)))
        return

    if a.semua:
        for x in agen:
            print(f"  {x['nama']:22s} {x['phase']:9s} {x['risk']:9s} {x['deskripsi'][:70]}")
        return

    teks = " ".join(a.tugas)
    fase = [a.phase] if a.phase else fase_dari(teks)
    hasil = [x for x in agen if (not fase or x["phase"] in fase) and (not a.risk or x["risk"] == a.risk)]

    def skor(x: dict) -> int:
        t = teks.lower()
        n = 0
        for kata in re.findall(r"[a-z]{4,}", t):
            if kata in x["deskripsi"].lower() or kata in x["nama"]:
                n += 3
        if x["phase"] in fase:
            n += 2
        if x["risk"] == "safe":
            n += 1
        return n

    hasil.sort(key=lambda x: (-skor(x), x["nama"]))
    if not hasil:
        print("  tidak ada agen cocok; pakai --semua atau --peta")
        return
    print(f"  kandidat agen ({len(hasil)}) untuk: {teks or a.phase or a.risk or '-'}")
    for x in hasil[:10]:
        print(f"  {x['nama']:22s} {x['phase']:8s} {x['risk']:9s} {x['deskripsi'][:62]}")
        print(f"      berkas: references/agents/{x['nama']}.md  (ada: {x['ada']})")


if __name__ == "__main__":
    main()
