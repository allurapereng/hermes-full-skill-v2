#!/usr/bin/env python3
"""Kosongkan riwayat chat Hermes + kecilkan state.db. Aman diulang.

Pakai:
    python3 bersih-chat.py              # backup dulu, lalu hapus + VACUUM
    python3 bersih-chat.py --tanpa-backup

Tidak menyentuh skills/, config.yaml, memories/ (kecuali diminta terpisah),
maupun berkas state.db itu sendiri.

Catatan operasional: sesi yang SEDANG berjalan masih dipegang gateway di memori.
Setelah skrip ini, gateway akan menulis ulang percakapan aktif. Minta operator
kirim `/new`, lalu jalankan skrip ini sekali lagi untuk hasil 0 yang benar.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sqlite3
import sys
import tarfile
import time
from pathlib import Path


def hermes_home() -> Path:
    return Path(os.environ.get("HERMES_HOME") or (Path.home() / ".hermes"))


def ukuran(p: Path) -> str:
    try:
        n = p.stat().st_size
    except OSError:
        return "-"
    for sat in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {sat}"
        n /= 1024
    return f"{n:.1f} TB"


def backup(db: Path, home: Path) -> Path | None:
    tujuan = Path("/root/backup-chat")
    try:
        tujuan.mkdir(parents=True, exist_ok=True)
        nama = tujuan / f"chat-{time.strftime('%Y%m%d-%H%M%S')}.tar.gz"
        with tarfile.open(nama, "w:gz") as t:
            t.add(db, arcname="state.db")
            mem = home / "memories"
            if mem.exists():
                t.add(mem, arcname="memories")
        nama.chmod(0o600)
        return nama
    except Exception as e:  # noqa: BLE001
        print(f"  backup GAGAL: {e}")
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tanpa-backup", action="store_true")
    args = ap.parse_args()

    home = hermes_home()
    db = home / "state.db"
    if not db.exists():
        print(f"state.db tidak ada di {db}")
        return 1

    print(f"home      : {home}")
    print(f"state.db  : {ukuran(db)} sebelum")
    if not args.tanpa_backup:
        b = backup(db, home)
        print(f"backup    : {b if b else 'dilewati'}")

    try:
        c = sqlite3.connect(db, timeout=30, isolation_level=None)
        n_msg = c.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        n_ses = c.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        c.execute("DELETE FROM messages")
        c.execute("DELETE FROM sessions")
        for tabel in ("messages_fts", "messages_fts_trigram"):
            try:
                c.execute(f"INSERT INTO {tabel}({tabel}) VALUES('rebuild')")
            except Exception:
                pass
            
        c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        c.execute("VACUUM")
        ok = c.execute("PRAGMA integrity_check").fetchone()[0]
        sisa = c.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        c.close()
    except Exception as e:  # noqa: BLE001
        print(f"GAGAL: {e}")
        return 1

    print(f"dihapus   : {n_msg} pesan, {n_ses} sesi")
    print(f"sesudah   : {sisa} pesan | integritas {ok}")
    print(f"state.db  : {ukuran(db)} sesudah VACUUM")
    if ok != "ok":
        print("PERINGATAN: integrity_check bukan 'ok' — pulihkan dari backup.")
        return 2
    print("\nLangkah terakhir: minta operator kirim /new, lalu jalankan skrip ini sekali lagi")
    print("supaya percakapan yang masih hidup di memori gateway ikut terhapus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
