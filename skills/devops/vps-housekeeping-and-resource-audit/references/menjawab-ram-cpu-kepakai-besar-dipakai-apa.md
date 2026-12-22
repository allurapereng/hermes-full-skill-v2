# Menjawab "RAM/CPU kepakai besar, dipakai apa"

## Menjawab "RAM/CPU kepakai besar, dipakai apa"

- **RAM: `free -h` punya empat angka yang wajib disebut** — dipakai program, **buff/cache**, tersedia, swap. Angka
  "kepakai besar" hampir selalu **buff/cache kernel** (sisa baca-tulis disk) yang otomatis dipakai ulang saat program
  butuh; menyebutnya sebagai pemakaian program adalah diagnosis salah dan membuat operator mengira botnya bocor.
- **Pemakai RAM sungguhan:** `ps -eo pid,%mem,rss,args --sort=-rss | head`, lalu kelompokkan per aplikasi
  (bot python, node/vite, journald, chromium headless) dan sebut total per kelompok. Skrip siap pakai:
  `scripts/diagnosa_ram.py` — mengelompokkan RSS per aplikasi + menampilkan contoh proses terbesar tiap kelompok.
- **Jumlah RSS selalu lebih besar dari angka `used`.** Memori bersama (library python, fork chromium) dihitung ulang di
  tiap proses, jadi penjumlahan RSS bisa ~6 GB saat kernel mencatat 4,2 GB. Sebut selisih ini di awal penjelasan; kalau
  tidak, operator melihat dua angka yang bertengkar dan mengira ada yang salah hitung.
- **Turunkan RAM nyata dengan batas journald** (tidak mematikan bot): tulis
  `/etc/systemd/journald.conf.d/<nama>.conf` berisi baris `[Journal]` + `SystemMaxUse=64M` + `SystemMaxFileSize=16M` +
  `RuntimeMaxUse=32M`, lalu `systemctl daemon-reload` + `systemctl restart systemd-journald`. Terukur: RSS journald
  295 MB → 15 MB, journal di disk 192 MB → 64 MB.
- **CPU:** `nproc` + `uptime` (load average dibanding jumlah core) + `vmstat 1 3` (kolom `us`/`id`). Load 0,5 pada
  8 core = ringan; jangan menyimpulkan CPU sesak dari satu snapshot panel 1 detik.
- **Cari sisa proses menganggur:** kolom `etimes` besar (berhari-hari) dengan `%cpu` 0 = sisa pekerjaan lama; matikan
  per PID dan sebut umurnya sebagai temuan.
- Jelaskan juga **irama normal** bot (siklus scanner/analisa memberi lonjakan pendek) supaya angka sesaat tidak
  dibaca sebagai beban tetap.

