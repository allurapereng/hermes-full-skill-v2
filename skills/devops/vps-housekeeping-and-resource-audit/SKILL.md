---
name: vps-housekeeping-and-resource-audit
description: 'Use when bereskan sampah disk atau cek beban RAM/CPU.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, vps, disk, cleanup, ram, cpu, pm2, journalctl]
triggers:
  - hapus cache disk penuh
  - cek RAM CPU kepakai besar
  - pm2 jlist args
  - journalctl vacuum
  - bersihkan profil browser
dependencies:
  - bash
  - coreutils
  - procps
  - systemd
  - pm2
metadata:
  hermes:
    category: devops
---

# VPS housekeeping & resource audit

Kelas: membereskan disk/sampah (cache, cookie/profil browser, berkas tak terpakai) DAN menjelaskan ke
operator kenapa RAM/CPU "kepakai besar" beserta pemakainya. Dua pekerjaan ini biasanya diminta bersamaan.

## When to use

- "hapus semua cookies yang tidak berguna" / "hapus sampah file yang tidak terpakai" / disk menipis.
- "cek RAM sama CPU kenapa kepakai besar, dipakai apa saja" — minta penjelasan + angka, bukan opini.
- Sebelum pekerjaan berat baru (klon repo besar, sinkron chain, build image) untuk memastikan ruang & beban aman.

Bukan untuk: menghapus data produksi tanpa backup, mengubah partisi/LVM (`fdisk`, `mkfs`), atau
mengatur ulang alokasi memori kernel (`sysctl vm.*`) — itu perubahan besar yang butuh persetujuan
terpisah. Untuk membersihkan container/Docker pakai `docker-management`.

## Prosedur

1. **Inventaris dulu, hapus kemudian.** `df -h /` · `du -sh <kandidat>` · `du -sh /root/* | sort -hr | head -15` ·
   `ps -eo pid,etimes,%cpu,%mem,rss,args --sort=-rss | head -15`. Kandidat yang tidak diukur jangan disentuh.
2. **Cek siapa yang memakai — termasuk ARGUMEN prosesnya.** `pm2 jlist` (JSON) → `pm_exec_path` **dan
   `pm2_env.args`** memberi folder yang benar-benar dijalankan/dioperasikan PM2 (data dir sering hanya muncul
   di `args`, mis. `--data-dir /root/<proyek>/data`), dan `ps -eo args | grep -o '<pola path>'` menunjukkan
   profil/data yang dipegang proses hidup. Kalau ada proses PM2 yang masih memegang data: `pm2 stop <nama>` →
   `pm2 delete <nama>` → `pm2 save` DULU, baru folder dihapus — menghapus data di bawah proses hidup
   menyisakan proses setengah jalan yang menulis ulang berkas. Sesudah hapus: `pm2 jlist` (proses lain tetap
   online) + `curl -o /dev/null -w '%{http_code}'` panel inti = 200.
3. **Buang yang pasti aman** (lihat `references/perintah-pembersihan.md`): cache paket (pip/npm/apt),
   journal dipangkas (`journalctl --disk-usage` lalu `journalctl --vacuum-time=7d` atau `--vacuum-size=500M`),
   `__pycache__` **per folder proyek**, log PM2, `/tmp` yang lebih tua dari 2 hari (kecuali profil browser aktif).
4. **Triage cookie/profil browser** (bagian di bawah) — ini yang biasanya dimaksud "cookie tidak berguna".
5. **Diagnosa RAM/CPU** dan susun laporan dengan angka: sebelum→sesudah untuk disk, dan empat angka untuk RAM
   (program · buff/cache · tersedia · swap). Ingat `free -h`: kolom `available` adalah perkiraan yang benar
   untuk "sisa yang bisa dipakai", bukan `free`; `buff/cache` termasuk cache yang bisa diklaim ulang.
6. **Kandidat besar yang bisa dibuat ulang JANGAN dihapus sendiri**: laporkan ukurannya + biaya pembuatan ulang
   (mis. "data sinkronisasi chain 70 GB, bisa disinkron ulang; bilang satu kata kalau mau kubuang"). Menghapus data
   besar yang tidak bisa dipulihkan tanpa persetujuan mengubah pekerjaan bersih-bersih menjadi kerugian.
7. **Tulis laporan ke berkas** (mis. `/root/PEMBERSIHAN-<tanggal>.md`: tabel sebelum/sesudah, daftar yang dibuang,
   yang disimpan, kandidat besar yang menunggu keputusan) lalu ringkas angkanya di chat. Operator memeriksa berkasnya
   sendiri; klaim "sudah bersih" tanpa angka ditolak.

## Contoh audit singkat

```bash
df -h / ; df -i / ; free -h
du -sh /root/* | sort -hr | head -15
pm2 jlist | python3 -c "import json,sys; [print(p['name'], p['pm2_env'].get('pm_exec_path'), p['pm2_env'].get('args')) for p in json.load(sys.stdin)]"
journalctl --disk-usage
journalctl --vacuum-time=7d
ps -eo pid,etimes,%cpu,%mem,rss,args --sort=-rss | head -15
```

## Triage cookie / profil browser

Profil browser (Camoufox/Chrome) adalah tempat cookie hidup; ukurannya hampir seluruhnya `cache2` (bisa >1 GB/profil),
**bukan** cookienya. Maka keputusannya dua tingkat:

1. **Tentukan profil mana yang masih berharga dari ISI, bukan dari namanya:**
   `for p in */; do grep -ao "intigriti\|hackerone\|whitebit\|bugcrowd\|tickets" "$p/cookies.sqlite" | sort -u; done`.
   Profil yang memuat platform yang masih dipakai → simpan; sisanya (sisa pekerjaan lama yang sudah direset) → hapus.
2. **Profil yang disimpan tetap dibersihkan:** hapus `cache2 startupCache shader-cache safebrowsing crashes minidumps
   storage/temporary` + `storage/default/*/cache`. Login (cookies.sqlite + localStorage) tetap hidup, ruang kembali.
3. **Verifikasi dengan `du -sh`** folder profil sebelum→sesudah dan sebut angkanya (mis. 3,9 GB → 0,7 GB, 22 profil
   dibuang, 6 profil sesi dipertahankan).
4. Jangan menyentuh folder program browser — menghapusnya memaksa unduh ulang 2+ GB dan mematikan semua otomasi web.

## Edge case

- **Proses PM2 hidup memegang folder** → hentikan dulu; kalau tidak, disk terisi ulang saat proses menulis log/data.
- **Journal tidak dibatasi** → `journalctl --disk-usage` bisa >1 GB; pakai `--vacuum-time=7d` (bukan `rm` langsung).
- **Cache di bawah `/root/.cache` dipakai saat ini** → cek `lsof +L1` untuk berkas terhapus yang masih terbuka.
- **Disk 100% penuh** → `df -i` cek inode juga, bukan hanya blok; hapus log aktif dengan `truncate -s 0`, bukan `rm`.
- **RAM "terpakai besar" tapi `available` lega** → itu buff/cache, bukan bocor; tunjukkan angka `free -h`.

## Guardrail

- Jangan `rm -rf` folder/profil tanpa mengukur `du -sh` dan daftar isi; simpan backup daftar berkas (`.txt`) jika ragu.
- Jangan pernah menghapus `~/.ssh`, kredensial, database, atau folder program browser.
- Jangan pakai `docker system prune --volumes` di sini; itu wilayah `docker-management`.
- Setiap angka "sebelum/sesudah" harus dari perintah nyata, bukan perkiraan.

## Verifikasi

- Jalankan `scripts/diagnosa_ram.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- Tabel sebelum/sesudah (disk, RAM 4 angka) ada di laporan dan cocok dengan `df -h` / `free -h` terbaru.
- Daftar yang dibuang dan yang disimpan tercatat; kandidat besar belum dihapus menunggu keputusan.
- Proses PM2 lain tetap online (`pm2 jlist`) dan endpoint inti merespons 200.

## Detail references

- `references/pitfall.md`
- `references/aturan-hapus-wajib.md`
- `references/menjawab-ram-cpu-kepakai-besar-dipakai-apa.md`
- `references/perintah-pembersihan.md`

## Sumber (dibuka saat run)

- https://man7.org/linux/man-pages/man1/free.1.html (definisi available vs buff/cache)
- https://www.freedesktop.org/software/systemd/man/latest/journalctl.html (--disk-usage, --vacuum-time/-size/-files)
- https://pm2.io/docs/runtime/reference/pm2-cli/ (jlist = daftar proses JSON)
- https://pm2.io/docs/runtime/guide/process-management/
