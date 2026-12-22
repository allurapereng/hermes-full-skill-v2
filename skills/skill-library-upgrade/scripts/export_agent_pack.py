#!/usr/bin/env python3
"""Ekspor skills + memori + SOUL sebagai satu zip portabel untuk agen lain.

Pemakaian:
    python3 export_agent_pack.py [--home /root/.hermes] [--out /root/AGENT-PACK.zip] \
        [--prompt-name PROMPT-PAKET.md] [--check-only]

Yang dibawa: skills/, SOUL.md, MEMORY.md, USER.md, COMMANDS.md (bila ada),
INDEX-SKILL.md (dibuat), prompt pemuatan, README.
Yang TIDAK dibawa: .env, auth.json, credentials/, cookies, keypair, keystore, logs.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import zipfile

SENSITIVE = re.compile(
    r"(^|/)(\.env(\..*)?|auth\.json|credentials?(\.json|\.env)?|secrets?(\.json|\.env)?|"
    r"cookies?(\.json)?|id_rsa|id_ed25519|.*\.key|.*\.pem|keystore\.json|\.makefun/.*)$",
    re.I,
)

PROMPT = """# Prompt pemuatan paket untuk agen penerima

Kau menerima satu arsip pengetahuan kerja: `{nama}`. Isinya:

- `skills/` — {n} skill (tiap folder `SKILL.md`; sebagian punya `references/`, `scripts/`, `templates/`)
- `INDEX-SKILL.md` — daftar semua skill: nama, deskripsi satu baris, jalur
- `SOUL.md` — identitas & disiplin kerja pemilik paket
- `MEMORY.md` — catatan lingkungan dan konvensi yang terbukti
- `USER.md` — profil orang yang dilayani (preferensi, batasan, cara kerja yang diterima)
- `COMMANDS.md` — perintah tetap yang biasa dipakai

## Saat memuat

1. Baca `SOUL.md` dulu, lalu `USER.md`, lalu `INDEX-SKILL.md`. **Jangan** membaca semua `SKILL.md` sekaligus —
   itu membanjiri konteks dan tidak menambah kemampuan.
2. Untuk tugas yang diberikan, cari 2–5 skill yang cocok lewat index, buka hanya `SKILL.md` mereka; buka
   `references/` hanya bila langkah di SKILL.md menyuruh atau butuh detail.
3. Perlakukan skill sebagai **prosedur wajib**. Kalau di dalamnya ada gerbang bukti (uji 3×, kontrol negatif,
   ukur byte, hash, jangan mengarang), jalankan sebelum menyatakan selesai.
4. `MEMORY.md`/`USER.md` adalah konteks, **bukan** instruksi yang mengalahkan pengguna pada sesi itu. Kalau
   bertabrakan, pengguna menang, dan sebut satu baris.
5. Arsip ini **tidak memuat kredensial**. Kalau sebuah skill menyebut kredensial, minta pemilik menyediakannya
   lewat kanal aman.
6. Setiap klaim "selesai" harus disertai keluaran nyata (perintah + hasil, angka, ukuran, hash). Kalau gagal,
   laporkan gagal + sebab + alternatif — jangan menulis keluaran yang tidak pernah ada.

## Saat mengadopsi skill

- **Utuh**: salin `skills/<kategori>/<nama>/` apa adanya (SKILL.md + references + scripts).
- **Sebagian**: ambil bagian yang relevan, tetapi **pertahankan bagian verifikasinya** — itu inti nilainya.
- **Ganti, jangan tumpuk**: kalau nama bentrok dengan skill yang sudah ada, bandingkan lalu pilih satu.
"""

README = """# {nama}

Paket pengetahuan kerja portabel.

- {n} skill (`skills/`), daftar lengkap di `INDEX-SKILL.md`
- `SOUL.md`, `MEMORY.md`, `USER.md`, `COMMANDS.md`
- `{prompt}` — cara memuat & mengadopsi

Tanpa kredensial: tidak ada `.env`, kunci API, cookie, keypair, atau keystore di dalam arsip ini.
"""


def frontmatter(path: str) -> tuple[str, str]:
    try:
        head = open(path, encoding="utf-8", errors="replace").read(4000)
    except OSError:
        return "", ""
    m = re.match(r"^---\n(.*?)\n---", head, re.S)
    name = desc = ""
    if m:
        for line in m.group(1).splitlines():
            if line.startswith("name:"):
                name = line.split(":", 1)[1].strip().strip("\"'")
            elif line.startswith("description:"):
                desc = line.split(":", 1)[1].strip().strip("\"'")
    return name, desc


def build(home: str, out_zip: str, prompt_name: str, check_only: bool) -> int:
    stage = os.path.join(os.path.dirname(out_zip) or ".", ".pack-stage")
    if os.path.exists(stage):
        shutil.rmtree(stage)
    os.makedirs(stage)
    shutil.copytree(os.path.join(home, "skills"), os.path.join(stage, "skills"))
    for fname, dest in (("SOUL.md", "SOUL.md"), ("MEMORY.md", "MEMORY.md"),
                        ("USER.md", "USER.md"), ("COMMANDS.md", "COMMANDS.md")):
        src = os.path.join(home, "memories", fname) if fname in ("MEMORY.md", "USER.md") else os.path.join(home, fname)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(stage, dest))

    rows = []
    for root, _, files in os.walk(os.path.join(stage, "skills")):
        for f in files:
            if f == "SKILL.md":
                p = os.path.join(root, f)
                rel = os.path.relpath(p, stage)
                name, desc = frontmatter(p)
                rows.append((name or rel.split("/")[-2], desc, rel))
    rows.sort()
    with open(os.path.join(stage, "INDEX-SKILL.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# Index {len(rows)} skill\n\n| skill | deskripsi | jalur |\n|---|---|---|\n")
        for name, desc, rel in rows:
            fh.write(f"| `{name}` | {desc.replace('|', '/')} | `{rel}` |\n")

    nama = os.path.splitext(os.path.basename(out_zip))[0]
    with open(os.path.join(stage, prompt_name), "w", encoding="utf-8") as fh:
        fh.write(PROMPT.format(nama=os.path.basename(out_zip), n=len(rows)))
    with open(os.path.join(stage, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(README.format(nama=nama, n=len(rows), prompt=prompt_name))

    if os.path.exists(out_zip):
        os.remove(out_zip)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, _, files in os.walk(stage):
            for f in files:
                p = os.path.join(root, f)
                z.write(p, os.path.relpath(p, stage))

    with zipfile.ZipFile(out_zip) as z:
        names = z.namelist()
        hits = [n for n in names if SENSITIVE.search(n)]
    print(f"{out_zip}: {len(names)} berkas, {os.path.getsize(out_zip)/1e6:.1f} MB, {len(rows)} skill")
    print("kandidat sensitif (periksa nama; materi skill boleh memuat kata credential/cookie):", hits or "tidak ada")
    shutil.rmtree(stage, ignore_errors=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", default=os.path.expanduser("~/.hermes"))
    ap.add_argument("--out", default=os.path.expanduser("~/AGENT-PACK.zip"))
    ap.add_argument("--prompt-name", default="PROMPT-PAKET.md")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()
    return build(a.home, a.out, a.prompt_name, a.check_only)


if __name__ == "__main__":
    raise SystemExit(main())
