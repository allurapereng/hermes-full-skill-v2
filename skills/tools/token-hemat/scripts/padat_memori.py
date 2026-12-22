#!/usr/bin/env python3
"""Padatkan MEMORY.md / USER.md: buang duplikat mirip, patuhi anggaran token, arsipkan aslinya."""
import difflib
import re
import shutil
import sys
import time
from pathlib import Path

import tiktoken

E = tiktoken.get_encoding('cl100k_base')
ARK = Path('/root/.hermes/memories/arsip')
KUNCI = re.compile(r'(?i)(sandi|kredensial|\.key|token|ip |port |path |/root/|config|jangan |wajib|pakai |pakai:)')


def bersih(e):
    return re.sub(r'\s+', ' ', e).strip()


def padatkan(path, anggaran_token, ambang_mirip=0.74):
    teks = Path(path).read_text(errors='ignore')
    entri = [e.strip() for e in teks.split('\n§\n') if e.strip()]
    ARK.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, ARK / (Path(path).name + '.' + time.strftime('%Y%m%d-%H%M%S')))
    # prioritas: kunci penting dulu, lalu terbaru
    penting = [e for e in entri if KUNCI.search(e)]
    biasa = [e for e in entri if e not in penting]
    urut = list(reversed(entri))            # terbaru di depan
    urut.sort(key=lambda e: 0 if KUNCI.search(e) else 1)  # stabil: penting tetap di depan
    simpan, sidik = [], []
    dipakai = 0
    for e in urut:
        n = len(E.encode(e))
        if dipakai + n > anggaran_token:
            continue
        b = bersih(e)[:400].lower()
        mirip = any(difflib.SequenceMatcher(None, b, s).ratio() > ambang_mirip for s in sidik)
        if mirip:
            continue
        simpan.append(e)
        sidik.append(b)
        dipakai += n
    # kembalikan urutan kronologis
    indeks = {id(e): i for i, e in enumerate(entri)}
    simpan.sort(key=lambda e: indeks.get(id(e), 0))
    Path(path).write_text('\n§\n'.join(simpan) + '\n')
    print('  %s: %d → %d entri · %d token (buang %d)'
          % (Path(path).name, len(entri), len(simpan), dipakai, len(entri) - len(simpan)))


if __name__ == '__main__':
    padatkan('/root/.hermes/memories/MEMORY.md', int(sys.argv[1]) if len(sys.argv) > 1 else 35000)
    padatkan('/root/.hermes/memories/USER.md', int(sys.argv[2]) if len(sys.argv) > 2 else 6000)
