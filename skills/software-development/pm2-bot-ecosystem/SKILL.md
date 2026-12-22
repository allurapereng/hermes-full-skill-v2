---
name: pm2-bot-ecosystem
description: "Use when deploying or auditing PM2 bot processes."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# PM2 Bot Ecosystem Management

## Overview

Replaces screen+wrapper.sh architecture with PM2 as the primary process manager for crypto/airdrop bots. PM2 runs as independent systemd service (`pm2-root.service`), fully isolated from Hermes gateway restarts. Bots survive API key changes, model switches, and gateway downtime.

## Pemicu (When to Use)

- Deploy bot panjang (daemon auto-restart atau one-shot cron-restart) yang harus hidup lewat restart gateway.
- Migrasi bot dari `screen` + `wrapper.sh` ke PM2, atau membersihkan bot mati dari `pm2 list`.
- Bot perlu kirim notifikasi Telegram langsung (bukan lewat cron Hermes), atau panel/dashboard perlu dicek portnya.
- Audit kesehatan armada bot: status, log rotasi, laporan berkala ke operator.

**Bukan untuk:** layanan sistem murni tanpa PM2 -> unit systemd biasa; penjadwal Hermes -> cron Hermes; bot yang belum punya `ecosystem.config.js` -> siapkan dulu.

## Alur kerja

1. Cek keadaan nyata: `pm2 list`, `pm2 jlist`, `systemctl status pm2-root`; pastikan PM2_HOME yang sama dengan yang menjalankan bot.
2. Ubah/ tambah proses di `/root/ecosystem.config.js` (autorestart untuk daemon, cron_restart untuk one-shot; logrotate 10MB/7/compress).
3. Terapkan: `pm2 start ecosystem.config.js` (atau `pm2 reload`), lalu `pm2 save --force` dan cek `pm2 list` semua online.
4. Verifikasi port dengan `ss -tlnp | grep PORT`, dan cek bot benar-benar bekerja (log beberapa baris, bukan sekadar status online).
5. Bersihkan yang tak dipakai: `pm2 delete <bot>`, `pm2 save --force`, cek ulang port dibebaskan.
6. Untuk armada: pastikan satu pelapor `lapor_<kelompok>.py` interval ~20 menit mengirim fakta dari disk + verdict, anti-spam, saklar `<KELOMPOK>-STOP`.

## Perintah nyata

```bash
pm2 list
pm2 jlist | python3 -c "import json,sys; [print(p['name'], p['pm2_env']['status'], p['pm2_env'].get('restart_time')) for p in json.load(sys.stdin)]"
pm2 start ecosystem.config.js
pm2 reload ecosystem.config.js
pm2 save --force
pm2 describe <bot>
pm2 logs <bot> --lines 60 --nostream
pm2 delete <bot1> <bot2>
systemctl status pm2-root --no-pager
ss -tlnp | grep -E '8080|8095'
pm2 flush
```

## Jebakan

- `PM2_HOME` beda (mis. shell login vs systemd) -> `pm2 list` kosong padahal bot jalan; samakan PM2_HOME sebelum menyimpulkan mati.
- `pm2 save` tanpa `--force` bisa menolak menimpa dump lama -> proses hilang setelah reboot.
- Daemon mewarisi proxy env dari shell peluncur -> panggilan keluar gagal tanpa suara; mulai dari environment bersih.
- Status `online` bukan bukti hidup: proses bisa macet berjam-jam; cek `restart_time`, log terbaru, dan keluaran nyata.
- Panel `/download` di port 8095 dan proksi 8080; `https://` gagal bila NAT hanya memetakan 8080.
- Omzetkan rotasi log (10MB, simpan 7, compress) atau disk penuh dan bot berhenti menulis.
- Menghapus proses dari `pm2 list` bukan cara aman membersihkan daftar; ikuti pola aman di `references/membersihkan-pm2-list-tanpa-menghapus-bot-po.md`.
- Jangan memanggil `pm2` dari sesi agent yang PM2_HOME-nya bisa berbeda; lihat `references/pm2-home-which-daemon-am-i-talking-to.md`.

## Panel download (`/download`)

Panel download berjalan di folder `/root/download`, port 8095 (PM2 `download-panel`).
Hasil unduhan disajikan publik di `http://<ip>:8080/download/hasil/<nama-file>` lewat
proksi di atas. Panel tidak boleh diakses via `https://` jika NAT hanya memetakan
port 8080 tanpa 443.

## Tiap mesin periodik WAJIB punya pelapor ke operator

Otomatisasi tanpa pelapor dianggap cacat: operator bertanya "kenapa tidak memberi laporan" saat mesin
jalan tapi chat sunyi. Mesin yang hanya menulis log = mesin yang dianggap mati.

Pola yang dipakai (satu pelapor untuk sekumpulan mesin, bukan satu per mesin):

- Skrip `lapor_<kelompok>.py` dalam loop sendiri, interval 20 menit, dijalankan PM2 sebagai daemon.
- Isinya HANYA fakta yang dibaca dari disk/keadaan hidup: status tiap mesin (`pm2 jlist` → `pm2_env.status`),
  saldo/gas, jumlah percobaan + berapa yang benar-benar berhasil, ukuran tiap antrean, dan satu baris verdict.
- Anti-spam: hash isi pesan + kirim ulang hanya bila berubah, atau paksa kirim tiap 60 menit. Saklar berhenti
  berbasis berkas (`<KELOMPOK>-STOP`) supaya bisa dimatikan tanpa menyentuh PM2.
- Pesannya tidak boleh mengarang kemajuan: kalau hasilnya nol, tulis nol. Operator benci laporan optimistis
  yang runtuh saat diperiksa.

## Verification Checklist

- [ ] `ecosystem.config.js` exists at `/root/ecosystem.config.js`
- [ ] All bots listed with correct `autorestart` / `cron_restart`
- [ ] `pm2 list` shows all processes online
- [ ] `pm2 save --force` executed after changes
- [ ] `systemctl status pm2-root` active
- [ ] Log rotation configured (10MB, retain 7, compress)
- [ ] Global error handlers in all bot scripts (no `process.exit(1)`)
- [ ] Telegram notifications direct from bot (not Hermes cron)
- [ ] Crontab only has PM2 comment (no bot cron jobs)
- [ ] Dashboard ports verified with `ss -tlnp | grep PORT`

## PM2 Cleanup Pattern (Remove Unused Bots)

```bash
# 1. List all
pm2 list

# 2. Stop & delete unused (keep core: orbition, interlink, gxt, yessah, etc.)
pm2 delete <bot1> <bot2> <bot3> ...

# 3. Verify remaining
pm2 list

# 4. Persist
pm2 save --force

# 5. Verify ports freed
ss -tlnp | grep -E 'PORT1|PORT2|PORT3'
```

**Ports freed in this session:** 3100 (grofty-dash), various XREIGN/Gram ports
**Core bots retained:** gxt, interlink, interlink-web, orbition, orbition-dash, yessah, yessah-claim

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/memanggil-pm2-dari-sesi-agent-penjaga-lifecy.md` — Memanggil `pm2` dari sesi agent: penjaga lifecycle & daemon ganda
- `references/membersihkan-pm2-list-tanpa-menghapus-bot-po.md` — Membersihkan `pm2 list` TANPA menghapus bot (pola aman)
- `references/daemon-panjang-online-bisa-berarti-mati-berj.md` — Daemon panjang: `online` bisa berarti mati berjam-jam lalu
- `references/detail-references.md` — Detail references
- `references/port-allocation-reference-nat-vps-verified-2.md` — Port Allocation Reference (NAT VPS — VERIFIED 2026-09-24 from pm2 list + ss)
- `references/adopting-live-processes-pm2-no-longer-tracks.md` — Adopting live processes PM2 no longer tracks
- `references/daemon-mewarisi-proxy-dari-shell-peluncur-pa.md` — Daemon mewarisi proxy dari shell peluncur: panggilan keluar gagal tanpa suara
- `references/pm2-home-which-daemon-am-i-talking-to.md` — PM2_HOME: which daemon am I talking to?

## Rujukan lanjutan

- `references/roll-a-standing-rule-out-to-every-bot-jadika.md`
- `references/pm2-office-room-animasi-interaksi-bot.md`
- `references/mengedit-kode-mesin-restart-belum-tentu-memu.md`

## Sumber

- https://pm2.keymetrics.io/docs/usage/process-management/ — start/reload/delete/describe
- https://pm2.keymetrics.io/docs/usage/startup/ — `pm2 save`, startup systemd
- https://pm2.keymetrics.io/docs/usage/log-management/ — `pm2 logs`, flush, rotasi
- https://pm2.keymetrics.io/docs/usage/application-declaration/ — format `ecosystem.config.js`
