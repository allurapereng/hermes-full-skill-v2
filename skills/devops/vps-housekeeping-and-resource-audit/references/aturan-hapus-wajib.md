# Aturan hapus (WAJIB)

## Aturan hapus (WAJIB)

- **Hapus hanya dari daftar folder eksplisit, jangan selebar `/root`.** Runtime Hermes sendiri tinggal di bawah
  `/root/.hermes/tools/python-…`, sehingga `find /root -name __pycache__ -exec rm -rf` (atau `rm -rf` rekursif selebar
  `/root`) ditolak keras dan memang bisa merusak runtime. Jalankan per-folder proyek dalam satu loop, dan jangan pernah
  menyentuh `~/.hermes`.
- **Bentuk perintah yang lolos penjaga** (satu panggilan, ukur sebelum/sesudah di dalamnya):
  ```
  B=$(df --output=used / | tail -1)
  npm cache clean --force; python3 -m pip cache purge; journalctl --vacuum-size=32M; apt-get clean; pm2 flush
  for d in <proyek1> <proyek2> …; do [ -d "$d" ] && find "$d" -type d -name __pycache__ -print0 | xargs -0 -r rm -rf; done
  A=$(df --output=used / | tail -1); echo "hemat: $(( (B-A)/1024 )) MB"
  ```
  Terukur pada satu pass di VPS ini: **1.751 MB** (npm `_cacache` 559 MB · pip 910 MB · journal 64→32 MB · log PM2
  97→23 MB · `__pycache__` 14 proyek). `-print0 | xargs -0 -r` penting: nama folder ber-spasi di proyek lain akan
  membuat `xargs` tanpa `-0` menghapus path yang salah.
- **Penjaga host menolak SELURUH panggilan**, bukan hanya baris yang salah — kalau satu rantai memuat pola terlarang
  (`find /root … -delete`, `-exec rm -rf` di `/root`, `pkill -f`), tidak ada satu pun perintah di rantai itu yang jalan
  dan keluarannya kosong. Pisahkan: sapuan berbasis daftar folder di satu panggilan, hal lain di panggilan berikutnya.
  Jangan menyimpulkan "disk tidak bisa dibersihkan" dari satu penolakan.
- **Yang tidak boleh dihapus:** folder proyek operator (daftar proteksi di memory), `download*` milik operator,
  `.git` klon audit (bukti commit), arsip `*.tgz` backup, berkas cadangan `*.bak-*`, program browser
  (`/root/.cache/camoufox`, `/root/.local/share/solana`), toolchain yang dipakai audit (`/root/go`).
- **Matikan proses lewat PID**, bukan `pkill -f`: `ps -eo pid,args | awk '/[p]ola/{print $1}'` lalu `kill <pid>`.
  `pkill -f` pernah memutus shell proses lain.
- **Pencarian pola bisa membunuh pencarinya sendiri**: loop `for p in $(pgrep -f hermes); do … case "$c" in
  *PROMPT-X*) kill "$p";; esac; done` ikut mencocokkan cmdline perintah itu sendiri (string `PROMPT-X` ada di
  dalamnya) → shell pelaksananya mati di tengah loop dan sisa proses tidak tersentuh. Obat: pilih PID eksplisit
  (`ps -eo pid,args | grep -F '<nama berkas prompt>'`), atau kembalikan PID pembungkusnya saja dan jangan pakai
  pola yang muncul di perintah killer.
- **Pembungkus `sh -lic`/`bash -c` tidak mati oleh SIGTERM.** Setelah `kill <pid>` proses masih muncul dengan
  `etime` bertambah dan `%cpu 0.0` (menunggu anaknya). Matikan tuntas: anak dulu lalu pembungkus dengan `kill -9`,
  ```
  for c in $(ps -eo pid,ppid | awk '$2==<PID>{print $1}'); do kill -9 "$c"; done; kill -9 <PID>
  ```
  dan verifikasi dengan `ps -eo pid,args | grep -F '<penanda>' | grep -v grep | wc -l` = 0 — bukan dari keluaran
  pid manapun. Selesai berarti **0 proses**, bukan "sudah dikirim SIGTERM".
- **Jangan hapus `/tmp` mentah-mentah** — profil browser aktif hidup di sana (`/tmp/chrome-*`). Filter dengan
  `-mtime +2 -not -name '<pola profil>'`.
- **Sampah terbesar biasanya justru profil Chrome yatim dari sesi CDP lama** — akumulasi `/tmp/chrome-*`, `/tmp/cdp-*`,
  `/tmp/chr-*` bisa >6 GB dan tidak kelihatan kalau hanya `du -sh /tmp` yang dilihat. Ukur per direktori
  (`du -sh /tmp/* | sort -h | tail`) lalu bandingkan dengan pemakai nyata: `ps -eo args | grep -o 'user-data-dir=[^ ]*'`.
  Direktori yang **tidak** muncul di daftar pemakai = yatim, buang; yang muncul = simpan. Jangan mematikan Chrome orang
  lain hanya demi menghapus direktorinya.
- **Program browser bisa punya SALINAN usang setelah paketnya berganti nama** (mis. `~/.cache/camoufox` ditinggal
  setelah pindah ke `camoucat`). Pastikan dulu mana yang dirujuk kode hari ini (impor modul / jalur di skrip aktif);
  hapus salinan yang tidak lagi dipakai, sisakan yang aktif supaya otomasi web tidak perlu unduh ulang.
- **Ukur hasilnya**: `df -h /` sebelum dan sesudah, dan sebut selisihnya dalam GB. "Sudah dibersihkan" tanpa angka
  bukan bukti.

