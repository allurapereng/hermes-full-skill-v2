---
name: database-security
description: "Use when auditing database exposure and privileges."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, database, postgresql, mysql, mongodb, redis, hardening]
triggers:
  - "audit keamanan database"
  - "database terbuka ke internet"
  - "cek pg_hba / bindIp / protected-mode"
dependencies: [nmap, psql, mysql, mongosh, redis-cli]
metadata:
  hermes:
    category: security
    tags: [database, hardening, misconfiguration]
    related_skills: [cloud-k8s, api-security, attack-chain]
---

# Database Security Assessment

Audit database untuk engagement berizin: exposure jaringan, autentikasi, otorisasi, fitur berbahaya,
TLS, dan audit log. Fokus pada bukti yang bisa direproduksi, bukan daftar saran generik.

## When to use

- Ada aset database (PostgreSQL, MySQL/MariaDB, MongoDB, Redis, MSSQL) dalam scope pentest dan perlu
  dinilai konfigurasi serta kontrol aksesnya.
- Ditemukan port 3306/5432/6379/27017/1433 terbuka di hasil scan dan perlu triase: salah konfigurasi
  atau ekspektasi arsitektur.
- Perlu memeriksa eskalasi hak: user aplikasi bisa membaca tabel lain, menulis file, atau menjadi DBA.
- Bukan untuk: menguji injection lewat aplikasi web (pakai `api-security` / `web-class-playbook`);
  audit kode sumber aplikasi (pakai `code-audit`); database terkelola milik pihak ketiga tanpa izin tertulis.

## Pagar & batas

- **Read-only secara default.** Tidak ada `DROP`, `DELETE`, `UPDATE`, `FLUSHALL`, atau `CONFIG SET`
  pada instance produksi tanpa izin tertulis yang menyebut objek dan jam eksekusi.
- Jangan menembak kredensial ke akun nyata berulang kali: lockout dan rate limit bisa memutus layanan.
  Maksimal 3 percobaan per akun, atau pakai akun uji yang diberikan pemilik.
- Catat setiap perintah dan waktu. Jangan menyalin dump data pribadi ke mesin sendiri; ambil sampel
  minimal (1-2 baris) dan redaksi.
- Scope wajib menyebut host, port, kredensial/role yang boleh dipakai, dan apakah boleh menulis.

## Langkah kerja

1. **Peta exposure.** `nmap -sV -Pn -p 1433,3306,5432,6379,27017 --script "mysql-info,mysql-empty-password,ms-sql-info,redis-info,mongodb-info" <target>`.
   Cocokkan dengan security group / firewall: bind ke `0.0.0.0` + tanpa ACL = temuan, bukan sekadar info.
2. **PostgreSQL.** Cek `SHOW listen_addresses;`, `SHOW ssl;`, `SELECT * FROM pg_hba_file_rules;`
   (baris dengan `error` bukan NULL berarti konfigurasi rusak), `\du`, dan
   `SELECT rolname, rolsuper, rolbypassrls FROM pg_roles;`. `pg_hba.conf` dievaluasi berurutan dan
   aturan pertama yang cocok menang — baris `trust` di atas `scram-sha-256` membatalkan semuanya.
3. **MySQL/MariaDB.** `SELECT user,host,plugin FROM mysql.user;`, `SHOW GRANTS FOR 'app'@'%';`,
   `SHOW VARIABLES LIKE 'local_infile';`, `SELECT @@secure_file_priv;`. Privilege `FILE` + direktori
   `secure_file_priv` kosong = jalur tulis file.
4. **MongoDB.** Periksa `net.bindIp` dan `security.authorization` di `mongod.conf`; dari klien:
   `db.runCommand({connectionStatus:1})`, `db.getUsers()`, `db.getRoles()`. `authorization: disabled`
   berarti semua orang bisa admin. Ingat *localhost exception*: user pertama bisa dibuat lokal.
5. **Redis.** `INFO server | head`, `CONFIG GET protected-mode`, `ACL LIST`, `INFO keyspace`.
   `protected-mode yes` + `bind 127.0.0.1` adalah baseline. Periksa `rename-command`/ACL untuk
   `CONFIG`, `FLUSHALL`, `KEYS`, `DEBUG`, `MODULE`, `SHUTDOWN`.
6. **Fitur berbahaya.** MSSQL `xp_cmdshell` (`SELECT value FROM sys.configurations WHERE name='xp_cmdshell'`),
   PostgreSQL `COPY ... PROGRAM` dan `pg_read_file` hanya untuk superuser, MySQL UDF. Laporkan sebagai
   kondisi konfigurasi + role yang bisa memakainya, bukan sebagai exploit.
7. **Tulis temuan** dengan format: apa, bukti (perintah + output), dampak, role yang terdampak, perbaikan.

## Contoh

```bash
# PostgreSQL: auth rules + role berbahaya (read-only)
psql "host=db.example.internal dbname=app user=audit sslmode=require" \
  -c "SELECT line_number, type, database, user_name, address, auth_method, error FROM pg_hba_file_rules;" \
  -c "SELECT rolname, rolsuper, rolbypassrls, rolcanlogin FROM pg_roles ORDER BY rolsuper DESC;"

# Redis: baseline tanpa mengubah apa pun
redis-cli -h 10.0.0.5 -p 6379 --tls INFO server | grep -E "redis_version|config_file"
redis-cli -h 10.0.0.5 -p 6379 ACL LIST

# MongoDB: siapa yang login dan dengan role apa
mongosh "mongodb://audit@10.0.0.6:27017/admin" --quiet \
  --eval 'db.runCommand({connectionStatus:1}).authInfo.authenticatedUsers'
```

## Edge case

- **Managed service (RDS/Cloud SQL/Atlas):** `pg_hba.conf` tidak bisa diedit langsung; perubahan lewat
  parameter group (`rds.force_ssl`, `require_secure_transport`). Jangan laporkan "tidak bisa edit" sebagai
  temuan; laporkan setelan efektifnya.
- **Connection pooler (PgBouncer/ProxySQL):** IP sumber di log adalah pooler, bukan klien. Uji dari
  dalam jaringan yang sama agar kesimpulan "hanya localhost" tidak salah.
- **IPv6 dan Unix socket:** `bindIp: 127.0.0.1` tidak menutup `::1`; `listen_addresses='localhost'`
  bisa me-resolve keduanya. Cek `ss -lntp` di host.
- **Replika read-only / cluster:** replika sering memakai aturan auth lebih longgar. Periksa tiap node.
- **Redis 6+ ACL vs `requirepass`:** `requirepass` hanya menambah user `default`; ACL bisa memberi user
  terbatas akses penuh ke perintah administratif.
- **Tanpa kredensial:** jangan menyimpulkan isi data. Laporkan exposure dan minta kredensial audit.

## Kriteria selesai

- [ ] Daftar instance, port, versi, dan jalur akses (publik/internal) tercatat dengan bukti `nmap`/`ss`.
- [ ] Untuk tiap engine: metode auth, role berbahaya, TLS, dan fitur berbahaya diperiksa dengan output.
- [ ] Setiap temuan punya reproduksi langkah-demi-langkah dan perbaikan konkret (bukan "hardening").
- [ ] Tidak ada perintah destruktif dijalankan; jika ada, izin tertulis tercatat di laporan.
- [ ] Data sensitif diredaksi; sampel minimal.

## Sumber

- PostgreSQL: https://www.postgresql.org/docs/current/auth-pg-hba-conf.html (dibuka 2026-12-21) —
  urutan evaluasi `pg_hba.conf`, `pg_hba_file_rules`, reload via `pg_ctl reload`/`pg_reload_conf()`.
- MongoDB: https://www.mongodb.com/docs/manual/core/security-hardening/ (dibuka 2026-12-21) —
  bind default `localhost`, firewall, disable IP forwarding.
- Redis: https://redis.io/docs/latest/operate/oss_and_stack/management/security/ (dibuka 2026-12-21) —
  model kepercayaan, protected mode, ACL, TLS, disable perintah.
- Checklist internal: `references/db-misconfig-checklist.md`.
