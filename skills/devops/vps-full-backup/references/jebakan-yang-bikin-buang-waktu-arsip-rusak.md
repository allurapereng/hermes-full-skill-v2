# Jebakan (yang bikin buang waktu / arsip rusak)

## Jebakan (yang bikin buang waktu / arsip rusak)

- **"Semua isi Hermes + aplikasi" = ikut konfigurasi sistem, bukan cuma `/root`.** Daftar akar yang terbukti
  lengkap: `~/.hermes/{config.yaml,SOUL.md,AGENTS.md,.env,skills,memories,tools,plugins,cron}`, `/root/.secrets`,
  folder proyek (`ladang-dana`, `seedscope`, `mikrotik`, `kantor`, `rpc-pintu`, `token-hemat`, `pustaka-web`, ...),
  `/var/www/<situs>`, `/etc/x402`, `/etc/nginx/sites-enabled`, `/etc/systemd/system`, `/etc/hosts`,
  `/root/.pm2/dump.pm2`, dan `crontab -l` — semuanya dibutuhkan untuk menghidupkan ulang di mesin lain.
  Kecualikan runtime/vendor: `.venv`, `venv`, `node_modules`, `.git`, `__pycache__`, cache, `installs/`, `lsp/`,
  dan berkas >200 MB (catat di `_BACKUP/BERKAS-BESAR-DILEWATI.txt`).
- **`state.db` yang disalin saat sesi hidup bukan snapshot SQLite yang konsisten** — ikatkan risikonya di laporan
  ("beberapa baris sesi terakhir mungkin belum konsisten; skill/percakapan tetap utuh"), atau jalankan
  `scripts/checkpoint-sqlite.py` dulu. Jangan menjanjikan konsistensi penuh tanpa checkpoint.

- **"Satu file zip" = satu arsip utuh, jangan dipecah.** Jangan `split`, jangan multi-volume, jangan
  satu zip per topik bila operator minta "semua dalam 1 zip". 3 GB dalam satu `.zip` aman (`zipfile`
  dengan `allowZip64=True`); cadangan `.sha256` 100 byte di sebelahnya tetap dihitung satu arsip.
- **Catat yang dibuang DI DALAM arsip** (`_BACKUP/BERKAS-BESAR-DILEWATI.txt`, `_BACKUP/GALAT.txt`,
  `_BACKUP/README.txt`), tulis masing-masing SEKALI di akhir — menulis nama entri yang sama dua kali
  memicu `UserWarning: Duplicate name` di `zipfile` (arsip tetap utuh, tapi log jadi berisik).
- **Format `.sha256` untuk `sha256sum -c`**: berkas harus berisi `<hash>  <nama-berkas>` (dua spasi + nama),
  bukan hash saja. Setelah menambah berkas dengan `zip -u` (mis. `_BACKUP/crontab.txt` yang gagal di job utama),
  HITUNG ULANG sha dan tulis ulang `.sha256`, lalu buktikan `sha256sum -c` → `OK`.
- **Sebelum melapor, cek arsipnya masih ada di disk** (ukuran + sha + `unzip -t`); arsip besar di
  `/root/backup-*` bisa hilang tanpa jejak bila ada proses lain yang membersihkan. Kalau hilang di antara
  build dan lapor, katakan terus terang dan bangun ulang — jangan merujuk path yang sudah tidak ada.
- **`crontab -l` bisa gagal di job latar** (`No such file or directory: 'crontab'` karena PATH) — pakai
  `/usr/bin/crontab -l` atau tambahkan lewat `zip -u` setelah arsip jadi.
- **`zip -r` MENGIKUTI symlink.** `/etc/alternatives/nodejs -> /usr/bin/node` bikin binari 94 MB ke-copy
  ke arsip — dan karena `js` menunjuk file yang sama, ke-copy DUA kali. SELALU pakai **`zip -y`**
  (simpan symlink sebagai symlink); efek samping bagus: tidak membaca-tembus ke `/proc`/`/sys` lewat
  symlink seperti `/etc/mtab`. Terukur: 378 MB → 151 MB hanya dari flag ini.
- **`zip` MENAMBAH ke arsip yang sudah ada** — `rm -f "$OUT"` dulu, kalau tidak entri lama nyampur ke arsip baru.
- **`zip` balik exit code ≠ 0 saat ada warning** (file berubah saat dibaca, file spesial). Dengan `set -e`
  script berhenti SEBELUM verifikasi. Pakai `set -uo pipefail` + `zip ... || echo "peringatan, lanjut"`,
  lalu tetap buktikan lewat `unzip -t`. Warning `No such device or address` muncul kalau tree berisi socket/FIFO (`state/`, `runtime/`) — itu warning, bukan korupsi; buktinya tetap `unzip -t` + hitung file kunci, jangan bongkar ulang arsipnya.
- **`.venv` TIDAK relocatable** — menaruhnya di zip cuma bikin bengkak + harapan palsu. Buang, catat
  `python3.10 -m venv .venv && ./.venv/bin/pip install -r requirements.txt`.
- **Cache browser headless** (camoufox/playwright ~1,3-2,5G) dan binari alat agen = runtime, buang, catat cara fetch.
- **Prasyarat**: `command -v zip || apt-get install -y zip unzip` (VPS minimal sering belum ada `zip`;
  gejalanya script keluar exit 127 tanpa file).
- **`rsync` sering belum terpasang** di VPS minimal (`rsync: command not found`), dan fallback `cp -a`
  menyalin `.venv` (ratusan MB per proyek). Penyalin yang aman tanpa rsync:
  `tar -C /root $EXC -cf - proyek | tar -C $STG -xf -` dengan `EXC="--exclude=.venv --exclude=__pycache__
  --exclude=*.pyc --exclude=*.log --exclude=.env.bak.* --exclude=*.db-wal --exclude=*.db-shm"`. SELALU ukur
  hasilnya per proyek (`du -sh`) — kalau tiba-tiba 80 MB padahal kode kecil, venv ikut terbawa.
- **SQLite: `wal_checkpoint(TRUNCATE)` dulu, baru salin** `.db` (dan `.db-wal`/`.db-shm` tidak perlu ikut).
  Aman dilakukan saat aplikasi hidup; menghemat ruang besar (WAL 14 MB menyatu ke .db) dan membuat
  salinan konsisten satu berkas. Jalankan `scripts/checkpoint-sqlite.py` (glob semua `*.db` di /root,
  lewati cache) SEBELUM build — pakai modul `sqlite3` Python, bukan CLI `sqlite3` yang sering tidak
  terpasang di VPS minimal.
- **Arsip yang memuat kunci privat dompet / sandi panel JANGAN dikirim ke chat** walau ukurannya di bawah
  50 MB — aturan operator "kredensial tidak lewat chat" menang atas kemudahan. Serahkan lewat path + perintah
  `scp`, lalu tawarkan varian "tanpa rahasia" (buang `.env`, sesi, kunci dompet) kalau dia memang mau
  berkas di Telegram.
- **Nama file PERSIS** seperti yang diminta operator — jangan "merapikan" nama.
- **Archival proyek untuk DIKIRIM wajib dibangun ulang tepat sebelum kirim.** Arsip yang dibuat sebelum
  perbaikan terakhir tetap tampak sehat (`unzip -t` lulus) padahal isinya versi lama — kesalahan yang tidak
  terlihat sampai operator menjalankan berkas hasil ekstrak dan menemukan perilaku lama. Rakit in-process dari
  folder sumber dengan modul `zipfile` + daftar skip eksplisit (folder rahasia/`data/`, `.venv`, `__pycache__`,
  `*bak-*`, dotfiles) — tanpa `cp` ke folder staging dan tanpa menghapus berkas sementara, karena rantai shell
  `&&` dan hapus rekursif ditolak guard host ini; lalu lapor jumlah berkas + ukuran KB **dari arsip yang baru
  dibuat itu**, bukan dari angka ingatan.
- **Rahasia ada di dalam arsip** (`.env` berisi token, `.ssh` berisi kunci). Setelah jadi: `chmod 600` +
  ingatkan operator jangan membagikannya. Jangan pernah menyalin nilai kredensial ke laporan chat.

