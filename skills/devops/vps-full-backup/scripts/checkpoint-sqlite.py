#!/usr/bin/env python3
"""wal_checkpoint(TRUNCATE) semua DB sqlite di /root sebelum backup.

Salinan .db yang konsisten satu berkas (WAL menyatu, -wal/-shm tidak perlu ikut
ke zip). Aman dijalankan saat aplikasi masih hidup. Pakai modul sqlite3 Python —
CLI `sqlite3` sering tidak terpasang di VPS minimal.

Pakai: python3 scripts/checkpoint-sqlite.py
"""
import glob
import sqlite3

n = gagal = 0
for p in glob.glob("/root/**/*.db", recursive=True):
    if "/.cache/" in p or "/.hermes/cache/" in p:
        continue
    try:
        c = sqlite3.connect(p, timeout=5)
        c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        c.close()
        n += 1
    except Exception:
        gagal += 1
print(f"checkpoint OK: {n} DB, dilewati/gagal: {gagal}")
