#!/usr/bin/env python3
"""validasi_kompat.py — jalankan quick_validate.py upstream pada skill Hermes.

Masalah nyata: validator Anthropic hanya mengizinkan name, description, license,
allowed-tools, metadata, compatibility. Frontmatter Hermes wajib memuat vendor,
version, author -> validator menolak skill yang sebenarnya sah.

Cara kerja: salin SKILL.md ke direktori sementara, buang kunci di luar daftar
izin, jalankan validator upstream, lalu laporkan hasilnya. Berkas asli tidak
diubah.

Pakai:
  python3 validasi_kompat.py --validator /path/quick_validate.py <folder-skill>
Keluar 0 = valid, 1 = tidak valid / berkas hilang.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IZIN = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}


def buang_kunci(teks: str) -> str:
    if not teks.startswith("---"):
        return teks
    _, fm, isi = teks.split("---", 2)
    keluar, lewati_induk = [], False
    for baris in fm.splitlines():
        if baris and not baris[0].isspace() and ":" in baris:
            lewati_induk = baris.split(":", 1)[0].strip() not in IZIN
        if not lewati_induk:
            keluar.append(baris)
    return "---\n" + "\n".join(keluar).strip("\n") + "\n---" + isi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--validator", required=True)
    ap.add_argument("folder")
    a = ap.parse_args()
    src = Path(a.folder) / "SKILL.md"
    if not src.is_file():
        print(f"GAGAL: {src} tidak ada")
        return 1
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "SKILL.md"
        dst.write_text(buang_kunci(src.read_text()))
        r = subprocess.run([sys.executable, a.validator, td], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
