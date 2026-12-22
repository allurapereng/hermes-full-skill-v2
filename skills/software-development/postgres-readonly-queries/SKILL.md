---
name: postgres-readonly-queries
description: "Query PostgreSQL through a read-only guard script."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [postgres, sql, readonly, psycopg2, database, query]
triggers:
  - perlu menjelajah skema dan data PostgreSQL tanpa boleh menulis
  - ada beberapa koneksi database dan harus memilih yang tepat
  - ingin perlindungan berlapis dari INSERT/UPDATE/DELETE/DDL yang tidak sengaja
dependencies:
  - Python 3.8+
  - psycopg2-binary (pip install -r requirements.txt)
  - connections.json dengan kredensial read-only (chmod 600)
metadata:
  hermes:
    category: software-development
    tags: [postgres, sql, readonly, psycopg2, database]
    related_skills: [database-security, supabase]
---

# PostgreSQL read-only queries — query aman lewat skrip penjaga

`scripts/query.py` membuka sesi read-only, memvalidasi query secara konservatif,
menolak multi-statement, memasang timeout 30 detik, dan membatasi tampilan
10.000 baris. Proteksi ini mengurangi kecelakaan, bukan menggantikan izin server.

## When to use

- Query PostgreSQL dan akses harus benar-benar read-only (audit, eksplorasi, laporan).
- Perlu menjelajah beberapa database terkonfigurasi: pilih berdasarkan deskripsi, lihat tabel/skema.
- Butuh pertahanan berlapis melawan `INSERT/UPDATE/DELETE` atau DDL yang tidak disengaja.

**Bukan untuk:** migrasi, seeding, atau perubahan skema (pakai tool migrasi);
administrasi server/backup; koneksi dengan user yang punya hak tulis — skrip tidak
menggantikan kebijakan database.

## Langkah kerja

1. Siapkan konfigurasi: salin `connections.example.json` → `connections.json`, isi host/port/database/user/password/sslmode, lalu `chmod 600 connections.json`.
2. Pasang dependensi: `pip install -r requirements.txt`.
3. `python3 scripts/query.py --list` — pilih database yang deskripsinya cocok dengan maksud pengguna.
4. Jelajahi: `--db <name> --tables`, lalu `--db <name> --schema`.
5. Jalankan query dengan `--limit` wajar: `--db <name> --query "SELECT ..." --limit 100`.
6. Periksa keluaran; jangan menyalin data pribadi/rahasia ke laporan.
7. Bila perlu data lebih besar, lakukan agregasi di SQL, bukan menarik semua baris.

## Contoh

```bash
cp connections.example.json connections.json
chmod 600 connections.json
pip install -r requirements.txt

python3 scripts/query.py --list
python3 scripts/query.py --db prod --tables
python3 scripts/query.py --db prod --schema
python3 scripts/query.py --db prod \
  --query "SELECT status, count(*) FROM orders GROUP BY status" \
  --limit 50
```

```json
{
  "databases": [{
    "name": "prod",
    "description": "Main app database - users, orders, transactions",
    "host": "db.example.com", "port": 5432, "database": "app_prod",
    "user": "readonly_user", "password": "***", "sslmode": "verify-full"
  }]
}
```

Exit code: `0` sukses; `1` error (config hilang, auth gagal, query tidak valid, error database).

## Edge case

- **psycopg2 belum terpasang**: skrip keluar dengan pesan `pip install psycopg2-binary`; pasang dulu.
- **Kredensial salah/hilang**: config divalidasi sebelum koneksi; jangan menebak field.
- **Query ditolak validator**: validator memakai pemeriksaan kata kunci/semicolon konservatif, bukan parser SQL. Tulis satu statement `SELECT`/`WITH` yang sah.
- **Multi-statement**: `SELECT 1; DROP TABLE ...` ditolak; jangan memecah lewat trik.
- **Timeout 30s**: query berat dipersingkat/diindeks; naikkan batas hanya bila memang perlu dan tahu risikonya.
- **Tampilan 10.000 baris**: batas tampilan, bukan batas memori/server; `LIMIT` tetap wajib.
- **SSL**: default `verify-full`; jangan menurunkan ke `disable` di produksi.
- **Hak user**: sesi read-only tidak mengalahkan kebijakan server; user tetap harus read-only.

## Guardrail

- Jangan menuliskan password/kredensial ke log atau ringkasan; pesan error sudah disanitasi — jaga tetap begitu.
- Jangan mengubah skrip untuk melewati pemeriksaan query atau sesi read-only.
- Jangan mengklaim data lengkap bila hasil terpotong `--limit`/batas tampilan; sebut batasnya.
- Konfirmasi tujuan penggunaan bila data dapat memuat informasi pribadi/rahasia.

## Kriteria selesai

- `--list`/`--tables`/`--schema`/`--query` dijalankan dan keluarannya nyata, exit code diperiksa.
- Config memiliki izin 600 dan tidak ada kredensial di keluaran.
- Batas `--limit` dan status pemotongan dilaporkan.

## Sumber

- https://www.postgresql.org/docs/19/sql-set-transaction.html
- https://www.psycopg.org/docs/connection.html
- https://www.postgresql.org/docs/current/monitoring-stats.html

## Referensi lokal

`references/asli.md`, `scripts/query.py`, `connections.example.json`, `README.md`.
