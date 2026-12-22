---
name: vps-full-backup
description: 'Use when backing up a VPS or bot into one zip file.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [backup, vps, zip, manifest, sha256, sqlite, pm2]
triggers:
  - "back up semuanya atau back up folder bot jadi satu zip"
  - "buat arsip yang bisa dihidupkan ulang di mesin lain"
  - "operator minta 'buang sampah' disk VPS"
dependencies:
  - zip, unzip, sha256sum, df, du
  - scripts/backup-vps-zip.sh, scripts/buat-arsip-pengetahuan.py
  - akses baca ke ~/.hermes, pm2 (opsional)
metadata:
  hermes:
    category: devops
---

# Backup VPS / proyek bot / identitas agen → satu zip yang bisa dibangun ulang

## When to Use
Back up a VPS, bot project, or agent home to one zip.

- Operator minta backup VPS/bot/folder kerja jadi satu zip yang bisa dihidupkan ulang.
- Perlu arsip identitas agen (`~/.hermes`) yang terpisah dari arsip bot.
- Operator minta "buang sampah" disk dan angkanya harus dilaporkan sebelum/sesudah.

Kelas tugas: "back up semuanya / back up folder bot jadi satu zip". Hasil yang benar bukan arsip mentah,
tapi zip yang kalau di-extract di mesin lain bisa dihidupkan lagi TANPA menebak-nebak (ada manifest).

Bukan untuk: membersihkan disk saja tanpa membuat arsip (`devops/vps-housekeeping-and-resource-audit`), memindahkan akun lintas-bot skala kecil (`pm2-bot-ecosystem`), atau backup database terstruktur (dump SQL terpisah lebih tepat).

## Langkah kerja

1. Inventaris dulu: `df -h`, `du -sh` per folder, `pm2 list`, dan daftar folder yang wajib ikut (bot, `.hermes`, SOUL.md, creds).
2. Putuskan isi: buang runtime yang bisa dipasang ulang (`node_modules`, venv, cache), KEEP data, config, `.git` bukti, `findings/`.
3. Tulis manifest: tanggal, host, daftar isi, daftar yang dibuang + alasan + perintah pasang ulang, lokasi rahasia.
4. Bangun zip (`scripts/backup-vps-zip.sh`), lalu `unzip -t` dan `sha256sum`.
5. Uji di folder lain: extract, cek manifest terbaca dan perintah restore dijalankan sebagian (tanpa menimpa produksi).
6. Laporkan ukuran, jumlah entri, hasil `unzip -t`, sha256, dan perintah ambil.

## Perintah

```bash
df -h; du -sh /root/* 2>/dev/null | sort -h | tail -20
bash scripts/backup-vps-zip.sh
unzip -t /root/backup-vps-*.zip
sha256sum /root/backup-vps-*.zip
```

## Kelas kerja saudara: bersihkan disk VPS ("buang sampah") — dua tahap, angka dulu

Permintaan *"buang sampah yang tidak ada kaitannya dengan bot/scanner"* diselesaikan dengan **dua tahap terpisah**, bukan satu `rm -rf` besar — dan **tanpa menyentuh data operator**.

1. **Tahap 1 — cache & installer (aman, biasanya belasan GB):** `~/.cache/pip`, `~/.npm/_cacache`, cache browser headless, `~/.hermes/cache/scratch`, **cache DB milik aplikasi** (mis. `data/rpc_cache.db` — terbentuk ulang saat dipakai), installer yang sudah diekstrak (`*.tgz`, `cmdline.zip`), semua `__pycache__`, `apt-get clean`, `journalctl --vacuum-size=100M`, cache build bahasa (`go clean -cache`; `target/` Rust di luar repo kerja).
2. **Tahap 2 — dependensi vendored di klon kerja/audit:** `node_modules`, `cache`, `dist`, `build`, dan `target` Rust **hanya bila ada `Cargo.toml` di folder induknya**. Ini pemakan terbesar setelah tahap 1 (satu sesi: 22 GB dalam sekali sapu).

**Yang TIDAK disentuh — dan alasannya disebutkan ke operator:** `.git` klon audit (itu **bukti commit** untuk klaim dedup "kelas ini sudah diperbaiki di commit X" — membuangnya melemahkan laporan), folder backup, `findings/`/`forms/`/`evidence/`, `SOUL.md`, folder sekolah, `creds/`, dan **proyek operator yang tidak mirip bot** (periksa isinya dulu — jangan hapus karena namanya tidak mengandung "bot").

**Cara menghapus yang aman:** jangan `rm -rf */` atau `find … -exec rm -rf {} +` untuk pembersihan massal — pola itu bisa ditolak guard (dianggap menghapus interpreter), dan **saat perintah ditolak tidak ada satu pun bagiannya yang jalan** (termasuk heredoc penulis skrip di perintah yang sama). Pakai **deleter Python eksplisit**: daftar akar target + `os.walk` yang hanya menyentuh nama folder tertentu, **dry-run dulu** (cetak MB per target + total), lalu mode `--go`. Setelah itu laporkan angkanya: MB/GB per kelas · `df -h` sebelum→sesudah · **"PM2 online: N"** sebagai bukti panel/bot tidak terganggu · daftar yang sengaja TIDAK dibuang beserta konsekuensinya.

**Cache SQLite besar: bangun ulang, jangan `DELETE` + `VACUUM`.** Tabel cache jutaan baris (mis. 4,6 juta baris / 47 GB) memakan WAL 15 GB, dan proses `VACUUM` bisa menggantung sambil **menahan file yang sudah dihapus** sehingga `df` tidak turun sama sekali (terukur: 71 GB tertahan sampai proses dibunuh). Jalur yang benar: buat DB baru dengan skema yang sama (tabel + indeks) lalu `os.replace` ke nama aslinya; sisa WAL/SHM dihapus sebelum replace. Bukti keberhasilan dibaca dari `df -h`, bukan dari ukuran DB saja. Bila proses yang menahan file terhapus perlu dicari: pindai `/proc/*/fd` untuk target ber-akhiran ` (deleted)`.

**Hapus proses PM2 dengan daftar nama eksplisit, bukan pencocokan kata kunci.** Pola seperti `pm2 delete $(... | grep -E 'scan|sol|hunt')` ikut membunuh panel operator yang kebetulan mengandung potongan kata itu (`solscan`, `scan-board`, `analisa-scan`) — panel utama mati padahal bukan target pembersihan. Tulis daftar nama lengkap, **cetak daftar itu dulu** untuk dibaca, baru `pm2 delete <nama1> <nama2> …`, lalu `pm2 save`. Sesudahnya wajib cek dua hal: (a) setiap layanan yang dikecualikan masih hidup — panggil `pm2 start <ecosystem.config.js>` di folder proyeknya bila ikut terhapus, dan (b) port panel utama menjawab (mis. `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:<port>/`) — status PM2 saja tidak cukup kalau foldernya sudah dihapus dan prosesnya crash-loop.

## Kalau operator bilang "semuanya" tapi isinya ada binari besar

Jangan putuskan sepihak buang data, dan jangan juga bikin arsip 6 GB yang tidak bisa diunduh.
Pola yang benar: **buang runtime yang bisa dipasang ulang, lalu SEBUTKAN daftar buangnya + alasan +
perintah pemasangan ulang di laporan**, dan tawarkan versi penuh (byte-clone) kalau dia memang mau.
Zip penuh VPS dengan runtime ikut bisa 4× lebih besar dan mayoritas isinya binari OS, bukan data dia.

## Format laporan ke operator

Ringkas, Bahasa Indonesia, ada bukti: **ukuran + jumlah entri + hasil `unzip -t` + sha256 + perintah ambil**,
lalu tabel isi vs yang dibuang (dengan alasan singkat) dan catatan rahasia. Tanpa itu jangan bilang "selesai".
Tawarkan langkah berikutnya (pecah untuk Telegram / versi penuh / jadikan script permanen) dalam satu baris.

Backup khusus data akun lintas-bot (rsync kecil, ~1,6 MB) punya resep sendiri di skill `pm2-bot-ecosystem`.

## Pitfalls

- **`VACUUM` di WAL mode tidak mengembalikan `df`** selama file `-wal`/`-shm` atau proses lain memegang DB; dokumentasi SQLite menyebut WAL butuh checkpoint. Bangun DB baru + `os.replace` lebih pasti.
- **`rm -rf` massal ditolak guard** dan seluruh perintah (termasuk heredoc) tidak jalan; pakai deleter Python dengan daftar akar eksplisit.
- **`pm2 delete` dengan grep** membunuh proses yang namanya kebetulan cocok; tulis nama lengkap dan cetak dulu.
- **Zip berisi runtime** membengkak 4× dan sering gagal diunggah; manifest harus menyebut apa yang dibuang dan cara pasang ulang.
- **`unzip -t` wajib** sebelum melapor; arsip rusak tidak ketahuan dari ukuran.
- **Rahasia ikut terzip**: `.env`, `creds/`, private key — sebutkan di laporan dan tawarkan arsip terpisah/terenkripsi.
- **`.git` klon audit** adalah bukti commit; jangan ikut dibuang saat "bersih-bersih".
- **Mengandalkan status PM2** saja tidak cukup kalau foldernya sudah dihapus — proses bisa crash-loop; cek HTTP port.

## Guardrail

- Jangan pernah `rm -rf` tanpa dry-run yang angkanya dibaca operator; daftar target harus eksplisit.
- Jangan menghapus `SOUL.md`, `creds/`, `findings/`, `evidence/`, atau `.git` klon audit.
- Jangan menimpa arsip lama; beri nama dengan timestamp dan simpan sha256.
- Jangan mengklaim "selesai" tanpa `unzip -t` + sha256 + `df -h` sebelum/sesudah.

## Verifikasi

- Jalankan `scripts/backup-vps-zip.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan `unzip -t <arsip>` → "No errors detected".
- Uji satu kasus sah dan satu kasus salah; kedua arsip harus memberi status berbeda.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `unzip -t` bersih, sha256 tercatat, ukuran + jumlah entri dilaporkan.
- [ ] Manifest memuat daftar isi, daftar buang + alasan, dan perintah restore.
- [ ] Extract di folder lain berhasil dan manifest terbaca.
- [ ] Dry-run pembersihan (bila ada) menunjukkan angka per target sebelum `--go`.
- [ ] `df -h` sebelum/sesudah dan "PM2 online: N" dilaporkan untuk kelas pembersihan.

## Detail references
- `references/alur-urut-jangan-lompat-ke-zip.md` — Alur (urut — jangan lompat ke zip)
- `references/backup-identitas-agen-hermes-beda-dari-backu.md` — Backup identitas agen (`~/.hermes`) — beda dari backup bot
- `references/arsip-semua-yang-kita-bangun-kode-skill-find.md` — Arsip "semua yang kita bangun" (kode + skill + findings) — ringan, bukan byte-clone
- `references/jebakan-yang-bikin-buang-waktu-arsip-rusak.md` — Jebakan (yang bikin buang waktu / arsip rusak)
- `references/backup-sebelum-hapus-massal-reset-tooling.md` — Backup sebelum hapus massal ("reset tooling")
- `scripts/backup-vps-zip.sh` — berkas pendukung skill ini
- `scripts/buat-arsip-pengetahuan.py` — berkas pendukung skill ini

## Sumber

- https://www.sqlite.org/lang_vacuum.html — `VACUUM` membangun ulang DB, ruang bebas tidak kembali tanpa itu.
- https://www.sqlite.org/wal.html — WAL butuh checkpoint; file `-wal`/`-shm` ikut hidup.
- https://pm2.keymetrics.io/docs/usage/process-management/ — `pm2 start/delete/save`, `ecosystem`.
- https://linuxize.com/post/how-to-zip-files-and-directories-in-linux — `zip -r`, `unzip -t`, `-s` split.
