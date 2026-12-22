---
name: wp-site-health-auditor
description: "Use when fixing a WordPress Site Health report."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [wordpress, site-health, wp-cli, php, harden, performance]
metadata:
  hermes:
    category: software-development
---

# WP Site Health auditor

Membaca laporan `Tools → Site Health` lalu mengubahnya jadi perbaikan bertahap yang aman: satu perubahan,
backup dulu, lint, verifikasi situs masih hidup, dan sediakan perintah rollback.

## When to use

- User menempel laporan WordPress Site Health (`Tools > Site Health`), sebagai teks atau screenshot.
- User menempel debug info mentah (`Tools > Site Health > Info`) dan bertanya apa yang salah.
- User menyebut "site health", "recommended improvements", atau "critical issues" untuk situs WordPress.
- User minta membersihkan, mengeraskan, atau mempercepat instalasi WP berdasarkan layar itu.
- **Bukan untuk:** audit keamanan menyeluruh/harness pentest (pakai `security-audit` / `web-class-playbook`);
  menulis plugin/tema (pakai skill pengembangan WP); migrasi DNS/hosting; memperbaiki situs shared hosting yang
  tidak memberi akses SSH/WP-CLI sama sekali (hanya berikan langkah manual).

## Alur kerja

1. **Identifikasi masukan** — teks dari Status tab, teks dari Info tab (debug data), atau screenshot. Kalau
   screenshot, cek apakah semua nilai terbaca; minta teks kalau angka tidak jelas.
2. **Klasifikasikan** — Critical (merah) selalu diperbaiki lebih dulu dan dikonfirmasi; Recommended (kuning)
   dibagi tier risiko; Passed (hijau) dilewati — jangan "memperbaiki" atau memverifikasi ulang tes yang lolos.
3. **Kumpulkan fakta** — versi PHP/WordPress, limit upload, backend cache, izin file, akses WP-CLI/SSH. Jangan
   menebak nilai; tanya atau ukur.
4. **Safety dulu** — backup berkas spesifik yang akan disentuh **di luar web root**; konfirmasi backup
   situs/database penuh ada sebelum menghapus plugin/tema. Buat perintah rollback untuk tiap edit.
5. **Terapkan satu perubahan** — edit satu berkas, lint (`php -l`), reload homepage + wp-admin.
6. **Verifikasi & laporkan** — user atau Site Health re-run mengonfirmasi; jangan klaim selesai tanpa itu.

Tier umum: **Tier 1** hapus plugin/tema tidak aktif, matikan `WP_DEBUG_DISPLAY`, perbaiki visibilitas mesin
pencari, ganti tagline. **Tier 2** edit file (`wp-config.php`, `.htaccess`, `php.ini`), object cache, page cache,
`post_max_size` vs `upload_max_filesize`. **Tier 3** perubahan hosting/PHP version, permalink — permalink butuh
rencana redirect + flush CDN/cache; jangan dijalankan tanpa itu.

## Perintah nyata

```bash
# backup berkas yang akan disentuh, di luar web root
umask 077
backup_dir="../wp-site-health-backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup_dir"
cp -p wp-config.php "$backup_dir/wp-config.php"
cp -p .htaccess "$backup_dir/.htaccess"

# inventaris plugin/tema (konfirmasi sebelum hapus)
wp plugin list --status=inactive
wp theme list --status=inactive

# pencarian-replace: WAJIB dry-run dulu, tunjukkan keluarannya ke user
wp search-replace 'http://old.example' 'https://old.example' --all-tables --dry-run
wp search-replace 'http://old.example' 'https://old.example' --all-tables --precise

# lint setiap edit PHP sebelum reload
php -l wp-config.php

# rollback
cp ../wp-site-health-backups/<timestamp>/wp-config.php wp-config.php

# bila mengubah php.ini (butuh akses server), backup dulu:
cp php.ini php.ini.bak-<timestamp>
```

Contoh perubahan `wp-config.php` (backup dulu): `define('WP_DEBUG', true);` +
`define('WP_DEBUG_DISPLAY', false);` + `define('WP_DEBUG_LOG', true);` untuk produksi — jangan mematikan
`WP_DEBUG` sendiri bila user masih butuh log.

## Jebakan

- **`wp site-health` bukan perintah inti WordPress**; jangan mengarangnya. `wp site-health check` tidak ada di core
  setahu ini — verifikasi dengan `wp help` sebelum menyebutkannya.
- **`wp search-replace` tanpa `--dry-run`** bisa merusak data terserialisasi; selalu dry-run dan tunjukkan hasilnya.
- Jangan mengklaim perbaikan selesai tanpa user/re-run Site Health mengonfirmasi, apalagi untuk perubahan server-level.
- Jangan menebak nilai PHP/server (`upload_max_filesize`, ketersediaan cache) — tanya atau ukur.
- Jangan melewati bagian Safety untuk alasan apa pun, termasuk "cuma satu baris komentar".
- Jangan membatch beberapa edit Tier-2 dalam satu pass — Anda tidak tahu perubahan mana yang merusak situs.
- Jangan `chmod -R` seluruh web root atau mengubah izin berkas milik host (lihat `references/catalog.md`).
- `.htaccess` hanya berlaku di Apache + mod_php, bukan PHP-FPM/nginx; `php.ini` butuh akses server.
- Jangan menghapus plugin/tema sebelum backup penuh dikonfirmasi; deaktivasi saja belum cukup alasan.
- Site Health "passed" tidak perlu disentuh; mengubahnya menambah risiko tanpa manfaat.
- Jangan memakai `WP_DEBUG_DISPLAY` di produksi; log boleh, tampil error ke pengunjung tidak.

## Verifikasi

- Homepage dan `/wp-admin` masih 200 setelah tiap perubahan (mis. `curl -s -o /dev/null -w '%{http_code}'`).
- `php -l <file>` keluar "No syntax errors detected" untuk setiap berkas PHP yang diedit.
- `wp search-replace --dry-run` menunjukkan jumlah penggantian yang diharapkan sebelum versi nyata dijalankan.
- Rollback yang diberikan benar-benar mengembalikan berkas dari backup (uji path-nya ada).
- Klaim selesai hanya setelah keluaran alat / Site Health re-run diperiksa.

## Sumber

- https://wordpress.org/documentation/article/site-health-screen/
- https://developer.wordpress.org/advanced-administration/debug/debug-wordpress/
- https://developer.wordpress.org/cli/commands/search-replace/
- https://developer.wordpress.org/advanced-administration/server/server-info/

## Rujukan

- references/asli.md
- references/catalog.md
