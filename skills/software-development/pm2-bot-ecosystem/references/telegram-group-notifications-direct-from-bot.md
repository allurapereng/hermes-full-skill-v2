# Telegram Group Notifications (Direct from Bot)

## Telegram Group Notifications (Direct from Bot)

**Pattern:** Bots send directly to Telegram group via API — NO Hermes cron delivery.

```js
// In bot script
const TELEGRAM_GROUP_ID = '-1004332134610';
const TELEGRAM_BOT_TOKEN = '8917410183:AAH...'; // hardcoded or from env

async function sendTelegram(text) {
  await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: TELEGRAM_GROUP_ID, text, parse_mode: 'HTML' })
  });
}

// Call after successful claim/quest/mining
await sendTelegram(`✅ Claimed ${amount} ${token} for ${account}`);
```

**Migration from Hermes cron:**
1. Add `sendTelegram()` to bot script
2. Call after each success event
3. Remove Hermes cron jobs that only delivered notifications
4. Restart PM2 process

### Kirim-saja vs mendengarkan: satu token = satu poller

Token bot Telegram hanya boleh di-`getUpdates` oleh **satu proses**. Kalau Hermes gateway sudah memakai token itu (chat bot utama), proses lain yang ikut long-poll balas `HTTP Error 409: Conflict` dan pesannya tidak pernah sampai. Aturannya:

- **Mengirim pesan (sendMessage) aman dari proses sebanyak apa pun** dengan token yang sama — kirim notifikasi dari skrip PM2 ke chat yang sama selalu boleh.
- **Panel dengan tombol/perintah sendiri butuh BOT TERPISAH** (bikin lewat @BotFather), supaya poller-nya tidak berebut update dengan gateway. Simpan token bot panel lewat wizard `getpass` ke berkas `0600` di VPS — **jangan pernah minta token lewat chat**.
- Panel minimum yang berguna untuk operator: `inline_keyboard` berisi tombol ON / OFF / Status, handler `callback_query` yang mengubah saklar, plus cek `chat_id` pengirim agar orang lain tidak bisa mematikan scanner.
- Saklar paling tahan-banting: file penanda di disk (`touch state/ON` = hidup, `rm state/ON` = mati). Proses yang jalan sendiri membacanya tiap ronde, jadi ON/OFF tetap berlaku walau bot Telegram mati.
- Sertakan juga perintah teks (`/status`, `/on`, `/off`) karena sebagian operator lebih suka mengetik daripada menekan tombol.

### Job pendek / pelapor berkala — pakai loop daemon, bukan `cron_restart`

Job pelapor berkala (kirim ringkasan progress tiap 5 menit) yang dipasang sebagai `--cron-restart "*/5 * * * *"` bisa duduk di status **`errored` dengan kolom restart naik terus** sementara jadwalnya praktis mati — dan tidak ada yang sadar laporan berhenti datang karena `pm2 list` "kelihatan ada". Untuk job seperti ini pakai daemon yang mengatur jedanya sendiri:

```bash
cat > /root/<proj>/notify_loop.sh << 'EOF'
#!/bin/bash
while true; do
  /usr/bin/python3 /root/<proj>/notify.py 2>&1 | sed 's/^/[notify] /'
  sleep 300
done
EOF
pm2 start /root/<proj>/notify_loop.sh --name notify --interpreter bash
```

Status jadi `online` permanen, restart 0, dan gagal-ulang terlihat di log — bukan di kolom status. Tetap `pm2 save` setelahnya.

**Verifikasi job pelapor bukan dari kolom status.** Jalankan skripnya sekali di foreground (`/usr/bin/python3 notify.py; echo exit=$?`) dan lihat apakah pesannya benar-benar tiba. `status online` + log 0 byte, atau `errored` dengan restart besar, dua-duanya gejala — bukan bukti sehat.

**Berlaku untuk SEMUA job sekali-jalan — pemantau, pembersih, ringkasan harian — bukan cuma notifier.** Dipasang sebagai skrip sekali-jalan + `cron_restart`, PM2 bisa menampilkannya `errored` dengan kolom restart naik terus (terlihat: ribuan restart) atau `stopped` di antara jadwal, padahal jadwalnya jalan. Bungkus dengan satu wrapper serbaguna yang mengatur jedanya sendiri:

```bash
cat > /root/<proj>/loop.sh << 'EOF'
#!/bin/bash
set -u
SLEEP="${!#}"; CMD=("${@:1:$#-1}")
while true; do echo "[loop] $(date '+%H:%M:%S') ${CMD[*]}"; "${CMD[@]}" 2>&1 | sed 's/^/[loop-out] /'; sleep "$SLEEP"; done
EOF
pm2 start /root/<proj>/loop.sh --name <job> --interpreter bash -- /usr/bin/python3 /root/<proj>/job.py 1800
pm2 save
```

Status jadi `online` permanen dengan restart 0 untuk job apa pun (per jam, per 30 menit, per 6 jam). Untuk job yang memang harus jalan pada JAM tertentu (mis. ringkasan 2× sehari), loop dengan jeda 12 jam tetap lebih dapat diandalkan daripada `cron_restart` satu-kali-jalan — dan statusnya jujur.

**Notifier yang DIAM saat tidak ada perubahan = terlihat seperti sistem mati.** Operator menyimpulkan "scraper-nya mati?" dari ketiadaan pesan, bukan dari `pm2 list`. Tambahkan **heartbeat** berkala (mis. 2× sehari, atau loop 12 jam) berisi penanda hidup: versi terakhir, jumlah item hari ini, jumlah entri korpus, dan **status semua job**. Diam bukan tanda sehat di mata operator — ia tanda mati.

**Anti-spam: simpan hash isi, kirim hanya kalau berubah.** Notifier yang membaca file progress harus menghitung `sha256` isi pesan, membandingkan dengan state JSON kecil, dan **tidak mengirim** kalau tidak berubah. Tanpa ini operator dibanjiri pesan identik tiap N menit dan berhenti membacanya.

**Anti-spam lapis kedua: GERBANG COOLDOWN di disk — hash saja tidak cukup.** Proses yang baru di-restart atau loop yang baru mulai mengirim ulang karena state-nya belum sempat ditulis (dan setiap kali agen mengetes/men-debug notifier, itu satu pesan lagi). Simpan juga stempel waktu dan tolak kirim kalau jendelanya belum lewat:

```python
st = json.loads(ST.read_text()) if ST.exists() else {}
if time.time() - st.get("t", 0) < COOLDOWN:   # COOLDOWN = jendela laporan, mis. 1200
    print("(cooldown belum lewat - tidak kirim)"); return
...
ST.write_text(json.dumps({"t": time.time(), "h": sha256_isipesan}))
```

**Kontrak irama notifikasi (operator ini — jangan digabung seenaknya).** Keluhan muncul saat EMPAT notifier periodik hidup bersamaan (scan 5 menit + sekolah 20 menit + heartbeat + ringkasan 2 jam) — operator menyebutnya **spam** walau tiap pesan benar. Hasil negosiasi yang **disetujui dan bertahan**: tepat **dua kanal periodik**, masing-masing satu tugas, plus kanal **instan** untuk peristiwa penting:
- **laporan sekolah 20 menit** (loop 1200 s) — status pengetahuan/sekolah.
- **kartu scan 5 menit** (loop 300 s) — pekerjaan aktif + progres + hitungan baris merah.
- **INSTAN: temuan baru** — watcher cepat (loop 60 s) yang memindai berkas temuan/form baru lalu mengirim alert merah seketika, bukan menunggu jadwal.
- **INSTAN: pengetahuan baru** — pipeline pengumpul mengirim sendiri begitu ada item baru.
Sebelum menambah notifier: `grep -l 'api.telegram.org' /root/<proj>/*.py` untuk menemukan SEMUA pengirim, pastikan tiap kanal punya jadwal + tujuan berbeda, dan `pm2 delete` pengirim lama yang sudah tergantikan. Pada job periodik lama yang tinggal jadi pekerja senyap (mis. ringkasan 2 jam-an) **matikan fungsi kirimnya (jadikan print lokal) tetapi jangan hapus job-nya** kalau pekerjaannya masih dipakai.
**Pola watcher "alert temuan":** pindai direktori hasil (`forms/*.md`, `targets/*/findings/FINDING-*.md`), bandingkan hash `nama+ukuran` terhadap state JSON, kirim hanya untuk berkas BARU. Saat pertama dipasang ia membanjiri sekali dengan semua berkas lama — tandai run pertama sebagai seeding (atau kosongkan state setelah uji) supaya operator tidak menerima puluhan alert historis.

**Format laporan yang operator ini minta:** pendek (≤10 baris), ber-emoji penanda status (🟢 aman/terlindungi · 🟡 terhambat 403/429/challenge · 🔴 temuan/terbuka), progress bar `▓▓▓░░`, nama pekerjaan yang mudah dibaca (bukan kode internal), baris penutup berisi jumlah pekerjaan aktif + jumlah baris merah + jumlah form siap-kirim, dan timestamp. **Angka harus akurat** — kalau sebuah metrik hanya bisa dihitung dengan regex rapuh terhadap format berkas, tampilkan label tetap daripada menampilkan angka yang salah; satu angka keliru merusak kepercayaan seluruh laporan.

🔴 **`parse_mode: HTML` + teks dinamis = `HTTP Error 400: Bad Request`, pesan TIDAK pernah terkirim.** Isi progress/bot sering memuat `<`, `>`, `<=`, `->`; Telegram membacanya sebagai tag tak dikenal dan menolak seluruh pesan — gejalanya senyap (log cuma menulis error, chat tetap kosong). `html.escape()` seluruh body dinamis sebelum menyisipkannya ke template ber-`<b>`, atau kirim tanpa `parse_mode`.

🔴 **Saat MENULIS skrip notifier lewat heredoc, jangan menaruh regex di dalam f-string.** `f"...{re.findall(r'\*\*T(\d+)', teks)}..."` mati dengan `SyntaxError: f-string expression part cannot include a backslash`, dan setiap lapis escaping di dalam heredoc menambah sepasang backslash sampai polanya berhenti cocok — gejalanya halus: metrik tampil `0` padahal datanya ada, jadi laporan terlihat "kosong" tanpa error apa pun. Aturan: **hitung dulu ke variabel, baru masukkan variabel itu ke f-string**; dan kalau angka hasil ekstraksi tetap 0, ganti ke operasi string biasa (`splitlines()` + `startswith('### T')` + `int(...)`) yang bebas masalah escaping. Kalau tetap tidak yakin polanya benar, **tampilkan label tetap daripada angka yang salah** — satu metrik keliru merusak kepercayaan pada seluruh laporan.

🔴 **Kartu status yang membaca RIWAYAT file akan terlihat "beku" — operator menyimpulkan mesinmu mati.** Kartu progres yang membaca berkas history (mis. `PROGRESS.md`) menampilkan entri LAMA dari pekerjaan yang sudah selesai, lengkap dengan persentase statis — jadi angkanya tidak pernah naik walau semua mesin bekerja. Keluhan yang muncul persis: *"saya tidak melihat angka persennya naik, apa benar kamu sedang bekerja?"*. Aturan:
- **Filter kesegaran** sebelum menampilkan: hitung selisih jam-timestamp entri terakhir dengan sekarang; entri yang lebih tua dari jendela (mis. 45 menit) **tidak ditampilkan sebagai aktif**, tapi dihitung di baris `selesai: N`.
- **Hitung pekerja HIDUP dari sumber nyata**, bukan dari file riwayat: jumlah proses yang transkripnya baru berdenyut (mis. `~/.hermes/cache/delegation/live/*/task-*.log` dengan mtime < 10-15 menit) — tampilkan jumlah + namanya.
- **Kalau tidak ada pekerjaan aktif, katakan apa adanya** ("tidak ada agen hunt berjalan — mesin sekolah tetap aktif") daripada menampilkan angka beku. Jangan tambal dengan persentase karangan.
- Sebagai gantinya, minta pekerja baru **menulis tag sendiri** (`[SCX]`, `[IDX]`) di berkas progres tiap ~10 langkah supaya kartu berikutnya menampilkan gerak nyata.

### 🔴 Port sudah dipakai = pilih port bebas, JANGAN matikan aplikasi lain

Operator meminta panel baru di `:8080/<path>`, padahal port itu sudah dipegang aplikasi produksinya sendiri. Urutan yang benar:
1. `ss -ltnp | grep :<port>` lalu `ps -p <pid> -o cmd=` + `ls -l /proc/<pid>/cwd` → **tahu dulu aplikasi siapa** itu.
2. **Jangan mematikannya**, jangan menambal lalu meninggalkan patch. Cari port bebas (`ss -ltn | grep :<kandidat>` untuk beberapa kandidat berurutan), bind panel baru ke sana, dan beri operator URL port itu **plus penjelasan kenapa bukan port yang dia minta**.
3. Tawarkan integrasi proxy (lihat bagian reverse-proxy) sebagai langkah TERPISAH yang butuh izin, bukan diam-diam.

### 🔴 Menambal aplikasi miliknya sendiri: backup dulu, cek compile, siapkan rollback

Menambahkan cabang rute ke handler aplikasi yang sedang jalan (mis. `if self.path.startswith("/x")` di `do_GET`) gagal senyap kalau file punya **lebih dari satu kelas handler** — sisipan pertama bisa mendarat di kelas yang salah, aplikasi tetap `online`, dan rutenya tetap 404/501 sementara patchnya ada di disk. Sebelum menyentuh: `cp -a <app>.py <app>.py.bak-$(date +%s)`, sisipkan seperlunya, `python3 -c "import py_compile;..."`, dan **kalau compile gagal → pulihkan dari backup otomatis**; sesudah restart, uji rutenya (`GET` harus 200, `POST` harus 302/200 — 501 `Unsupported method` berarti hook tidak masuk ke kelas yang melayani). Kalau ragu, jalankan panel sebagai layanan TERPISAH di port sendiri: lebih aman dan tidak menyentuh produksi.

### 🔴 Panel dengan prefix jalur saja = 404 saat operator mengetik `/login`

Aplikasi yang hanya melayani `/<prefix>` (mis. `/gila`) akan menjawab 404 begitu operator mengetik `http://ip:port/login` atau `http://ip:port/`. Normalisasi jalur di awal handler: buang prefix kalau ada (`p[5:] or "/"`), lalu layani **`/` dan `/login` dan `/<prefix>` dan `/<prefix>/login`** dengan halaman yang sama. Untuk panel yang tampak "kosong" sesudah login, cetak isi yang berguna sejak awal (daftar modul yang akan dijalankan + riwayat scan terakhir), bukan halaman yang menunggu aksi.

