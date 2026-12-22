#!/usr/bin/env python3
"""promote.py — usul baris skill dari hasil panen. TIDAK PERNAH menulis ke skill.

Gerbang promosi (satu-satunya aturan yang penting):
  sebuah ide hasil panen boleh menjadi baris skill HANYA bila bisa diuji hari ini.
  "Menarik" bukan alasan. Tanpa perintah uji, kandidat masuk bagian PERLU UJI.

Masukan: JSONL dari harvest.py (atau berkas apa pun dengan field judul/url/ringkas).
Keluaran: berkas proposal markdown berisi 3 bagian:
  SIAP       — punya perintah uji (dari --uji-map atau aturan bawaan per jenis)
  PERLU UJI  — ide bagus, belum ada cara menguji sekarang
  DIBUANG    — tanpa URL/artefak, atau duplikat judul

Pemakaian:
  promote.py --masuk baru.jsonl --keluar usul-skill.md
  promote.py --masuk baru.jsonl --skill ~/.hermes/skills/web3/foo/SKILL.md --maks 5
  promote.py --masuk baru.jsonl --uji-map uji.json      # {"kata": "perintah"}

Berkas uji-map: {"camel-netty": "grep -rn camel-netty pom.xml", "...": "..."}
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

# Aturan bawaan: jenis -> (cara uji hari ini, alasan)
BAWAAN = {
    "kev": ("cari versi produk ini di inventaris kita; kalau ada dan < versi patch, "
            "uji perintah PoC di lab sendiri",
            "CISA menandainya sudah dieksploitasi di lapangan — prioritas patch, bukan teori"),
    "advisory": ("cek versi paket di proyek kita (lockfile/SBOM), bandingkan dengan "
                 "rentang terdampak, lalu jalankan uji regresi di lab",
                 "advisory resmi = jalur serangan yang sudah ditulis, tinggal dicocokkan"),
    "exploit": ("jalankan PoC di container lab dengan layanan versi terdampak versi lokal",
                "PoC publik berarti klaim bisa diverifikasi hari ini"),
    "paper": ("cari artefak PoC di repo penulis; kalau ada, jalankan di lab; "
              "kalau tidak ada, jadikan hipotesis, bukan aturan",
              "paper tanpa artefak tidak bisa diuji — nilainya untuk arah, bukan bukti"),
    "mailing-list": ("ambil patch/CVE di utasnya, uji di lab dengan versi sebelum patch",
                     "utas oss-sec hampir selalu memuat patch = pembanding positif"),
    "research": ("cari PoC di repo blog itu; kalau tidak ada, catat sebagai teknik",
                 "blog riset sering memuat teknik tanpa artefak"),
}

KATA_KUAT = re.compile(r"(rce|remote code|bypass|auth|inject|overflow|uaf|use-after|"
                       r"deserial|traversal|ssrf|xxe|smuggl|race|privilege|"
                       r"cve-\d{4}-\d+|ghsa-|path traversal|leak)", re.I)


def skor(item: dict) -> int:
    t = f"{item.get('judul','')} {item.get('ringkas','')}"
    s = len(KATA_KUAT.findall(t)) * 2
    if item.get("jenis") in ("kev", "exploit"):
        s += 3
    if item.get("waktu_iso"):
        s += 1
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description="Usul baris skill dari hasil panen (tanpa menulis skill).")
    ap.add_argument("--masuk", required=True, help="JSONL hasil harvest")
    ap.add_argument("--keluar", default="usul-skill.md")
    ap.add_argument("--skill", help="SKILL.md tujuan (hanya dibaca, untuk konteks)")
    ap.add_argument("--uji-map", help='JSON {"kata": "perintah uji"}')
    ap.add_argument("--maks", type=int, default=8)
    a = ap.parse_args()

    peta = {}
    if a.uji_map and os.path.exists(a.uji_map):
        peta = json.load(open(a.uji_map, encoding="utf-8"))
    konteks = ""
    if a.skill and os.path.exists(a.skill):
        konteks = open(a.skill, encoding="utf-8", errors="replace").read(400)

    item = []
    with open(a.masuk, encoding="utf-8") as f:
        for baris in f:
            baris = baris.strip()
            if not baris:
                continue
            try:
                item.append(json.loads(baris))
            except json.JSONDecodeError:
                continue

    terlihat, siap, perlu, buang = set(), [], [], []
    for i in item:
        judul = (i.get("judul") or "").strip()
        kunci = re.sub(r"\W+", "", judul.lower())[:60]
        if kunci in terlihat:
            buang.append((i, "duplikat judul"))
            continue
        terlihat.add(kunci)
        if not judul or not (i.get("url") or "").strip():
            buang.append((i, "tanpa URL/artefak"))
            continue
        uji = ""
        for kata, perintah in peta.items():
            if kata.lower() in (judul + " " + (i.get("ringkas") or "")).lower():
                uji = perintah
                break
        if not uji:
            uji, alasan = BAWAAN.get(i.get("jenis", ""), ("", ""))
        (siap if uji else perlu).append((i, uji))

    siap.sort(key=lambda x: -skor(x[0]))
    perlu.sort(key=lambda x: -skor(x[0]))

    baris = ["# Usul baris skill (dari panen)", "",
             f"Sumber: `{a.masuk}` · {len(item)} item · "
             f"{len(siap)} siap · {len(perlu)} perlu uji · {len(buang)} dibuang", "",
             "> Berkas ini **usulan**. Tidak ada SKILL.md yang ditulis oleh alat ini;",
             "> tempel manual setelah perintah ujinya benar-benar dijalankan.", ""]
    if konteks:
        baris += [f"Tujuan: `{a.skill}`", "", "```", konteks.strip()[:300], "```", ""]

    baris += ["## SIAP — bisa diuji hari ini", ""]
    for i, uji in siap[:a.maks]:
        baris += [f"### {i['judul'][:110]}",
                  f"- sumber: {i.get('sumber','?')} · {i.get('waktu_iso','?')} · {i.get('url','')}",
                  f"- aturan yang diusulkan: *{i.get('ringkas','')[:200] or 'lihat sumber'}*",
                  f"- cara uji: `{uji}`",
                  f"- perintah tempel: `skill_manage patch name=<skill> old_string=\"## Referensi\" "
                  f"new_string=\"- {i['judul'][:80]} — {uji[:60]}\\n\\n## Referensi\"`", ""]
    baris += ["## PERLU UJI — belum ada cara menguji sekarang", ""]
    for i, _ in perlu[:a.maks]:
        baris += [f"- {i['judul'][:110]} ({i.get('sumber','?')}) — {i.get('url','')}"]
    baris += ["", "## DIBUANG", ""]
    for i, sebab in buang[:15]:
        baris += [f"- {(i.get('judul') or '?')[:90]} — {sebab}"]

    open(a.keluar, "w", encoding="utf-8").write("\n".join(baris) + "\n")
    print(f"{len(item)} item → {len(siap)} siap · {len(perlu)} perlu uji · "
          f"{len(buang)} dibuang")
    print(f"proposal: {os.path.abspath(a.keluar)} (tidak ada skill yang ditulis)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
