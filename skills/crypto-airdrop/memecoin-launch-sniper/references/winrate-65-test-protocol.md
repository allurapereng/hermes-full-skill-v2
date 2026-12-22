# Protokol uji winrate (target %) yang tidak menipu diri sendiri

## Masalah
Angka winrate dari bot yang jalan terus **tercampur aturan lama dan baru**.
Kalau panel bilang "70%" padahal 40 tembakan pertama pakai aturan lama, itu
bukan bukti apa pun. Operator harus bisa bilang "coba dulu, beneran di atas X%?"
dan jawabannya harus jujur.

## Pola yang terbukti (hoodsniper, 8 Okt 2026)
1. **Tanda mulai uji**: tulis `data/uji-mulai.json` = {sejak (epoch), sejak_wita,
   aturan (string), target_winrate_pct}. Semua alat baca ini; nol angka ajaib
   yang ditulis di dua tempat.
2. **Reset hitungan uji saat aturan berubah** — `data/risk-state.json`
   (`trades/wins/losses/pnl_usd/loss_streak`) di-zero, **hari (`day`) tetap**,
   **riwayat koin tetap** di `data/positions.json`, dan file lama di-backup ke
   `backups/risk-state.json.<stamp>-pre-<tujuan>`. WAJIB stop bot dulu sebelum
   menulis state (kalau tidak, proses yang jalan menimpa balik saat menyimpan).
3. **Alat ukur terpisah** `tools/winrate_now.py`: baca `positions.json`, hitung
   untung/rugi dari `realized_sol - entry_sol` per koin (bukan dari memori bot),
   lalu tampilkan N, winrate, **selang kepercayaan Wilson 95%**, juara/terburuk,
   dan pecahan per sumber. Mode `--sejak-uji` + pembanding semua riwayat.
4. **Aturan validitas**: N < 30 = "belum valid"; menang KETAT baru kalau batas
   BAWAH selang di atas target (realistis butuh ~80-100 tembakan). Panel harus
   menulis N dan tanda valid, supaya 3 tembakan tidak dibaca sebagai bukti.
5. **Baris target di laporan rutin** (Telegram), render di fungsi notif laporan:
   `🎯 target : 65% — ✅ DI ATAS / ❌ DI BAWAH · <i>N=.. (butuh >=30 biar valid)</i>`.
   Uji render offline dengan objek tiruan + `_notif` yang menangkap teks —
   jangan cuma percaya patch berhasil.

## Jebakan yang bikin bot MATI (kejadian nyata)
- Rangkaian `pm2 stop X && python patch.py && pm2 start X`: kalau patch GAGAL di
  tengah, bot tetap dalam keadaan STOP sampai ada yang menghidupkan. Selalu
  `pm2 list | grep <bot>` SETELAH menjalankan patch, dan jalankan patch di
  prompt terpisah dari perintah hidupkan.
- Anchor pencarian kode harus menyertakan indentasi yang BENAR. Cari baris
  docstring/label unik (mis. `        """Rekap uji ke Telegram ..."""`) daripada
  baris kode pendek yang muncul berkali-kali dengan indentasi beda -> kalau
  `str.index()` gagal, itu ValueError di tengah skrip, bukan patch sebagian.
## Sisipan f-string: `+ var +` di baris sendiri di dalam tanda kurung kurung
  literal (implicit concatenation) — jangan menempel `+ var` langsung di depan
  literal berikutnya (SyntaxError). Selalu `py_compile` sesudahnya.
- **Python 3.10: f-string TIDAK boleh memuat kutip SEJENIS di dalam `{}`.**
  `f"{float(cfg.get("konfirmasi_sec") or 0):.0f}"` -> SyntaxError
  `unmatched '('` (di 3.12 baru boleh). Solusi: baca dulu ke variabel lokal
  (`_kset = float(cfg.get("konfirmasi_sec") or 0)`) lalu pakai `{_kset:.0f}`;
  jangan pakai akal-akalan `chr(39)`.
- Setelah patch GAGAL dan file sudah separuh berubah: **pulihkan dari backup
  otomatis `.pre-<nama>` lalu jalankan ulang**, jangan tambal file yang separuh.

## Jeda konfirmasi sebelum beli (syarat masuk baru, 8 Okt 2026)
Masalah: koin yang naik tajam lalu dibeli langsung = beli di puncak (8 dari 21
koin puncaknya 0.0%, semuanya rugi). Solusi yang diminta operator: setelah
SEMUA syarat penuh (liq, mcap, naik minimal, skor), koin **ditahan 60 detik**
dan wajib masih naik.

- Fungsi terpisah `_konfirmasi(d, mc, naik) -> "lewat"|"tahan"|"buang"|"beli"`
  (bukan disebar di loop) supaya bisa diuji offline: 6/6 LULUS
  (baru -> tahan · jalan 30s -> tahan · 60s naik -> beli · 60s diam -> buang ·
  60s turun -> buang · fitur 0 -> lewat).
- Simpaned di dict tunggu: `konf_sejak`, `konf_mc`, `konf_naik`, `konf_log`
  (dengan `ubah=True` supaya ikut `_simpan_tunggu()` -> selamat kalau restart).
- **Jendela pantau (`mcap_wait_sec`) WAJIB > jeda konfirmasi**, kalau tidak koin
  keburu dibuang sebelum 60 detik selesai -> pakai 180s untuk jeda 60s.
- Yang ditolak jeda konfirmasi JANGAN hilang: kirim notif + masuk `_pantau_sisa_buang()`
  (tetap keliatan kalau dia ternyata naik setelah dilewat).
- Gerbang SKOR harus KERAS dan ada di jalur pantau (`_worker_mcap`), tidak cukup
  di jalur awal scan: dict `tunggu` bisa berisi koin dari sesi/config lama.
  Default `min_score` di kode sempat 0.0 (celah halus!) -> naikkan ke angka nyata.

## Syarat entri LIVE (8 Okt 2026 malam, setelah perintah operator)
| syarat | nilai | catatan |
|---|---|---|
| liq | >= $1.000 | gak kebaca = tunggu (fail-closed) |
| mcap | **DIHAPUS** (min_mcap_usd = 0) | operator: "syarat utama bukan mcap" |
| naik dari HARGA AWAL | **>= +14%** | acuan = mcap saat PERTAMA kelihatan |
| skor | >= 80 | gerbang keras |
| jendela pantau | 120 detik | naik 14% harus kejadian dalam jendela ini |
| pagar atas naik | tidak ada | sesuai kondisi sebelum perubahan sore |
| anti-rug | MATI | slippage beli 15% / jual 20% |

Pelajaran desain: operator memakai istilah **"harga awal"** dan memaksudkannya
sebagai titik PERTAMA koin kelihatan (bukan titik terendah, bukan harga rilis).
Bot sudah memakai acuan `mcap0` itu — saat menerima permintaan seperti ini,
yang diubah cukup `min_hijau_pct`; jangan ganti logika acuannya.
Semua syarat mcap (lantai & pagar) dimatikan cuma dengan `min_mcap_usd = 0`
karena `_putusan_mcap` dan `_rute_mcap` dua-duanya punya cabang `amb <= 0`.

## Kalibrasi cap kenaikan (21 koin nyata, mcap $7k-$30k)

## Rollback setelan ke titik waktu lama (prosedur aman)
Perintah "balikin setelan ke N jam lalu" gampang bikin kacau di bot yang kodenya
sudah berubah. Urutan yang benar:

1. **Petakan titik balik dari UMUR ISI, bukan nama file.** `cp -p` / `shutil.copy2`
   mempertahankan mtime, jadi `ls -lt` pada file backup memberi tahu isinya jam
   berapa, sedangkan nama file memberi JAM PENGAMBILAN. Tampilkan tabel singkat
   isi tiap titik (kunci penting saja) sebelum memilih — operator memutuskan dari situ.
2. **Snapshot kondisi SEKARANG dulu** ke `backups/pre-restore-<stamp>/` (config +
   semua data + kode). Baru setelah itu menimpa apa pun.
3. **Jangan lupa default di KODE.** Config terpakai = default kode di-update
   dengan isi file. Kunci yang TIDAK ada di config lama akan memakai default BARU
   (mis. `konfirmasi_sec: 60`, `max_naik_pct: 0.3`) -> rollback kelihatan berhasil
   tapi syarat barunya masih gigit. Set eksplisit ke netral (0) untuk semua gerbang
   yang dibatalkan, lalu **buktikan lewat banner** (banner mencetak config gabungan).
4. **Cek fitur yang hilang** karena config lama belum memilikinya (kunci tampilan
   seperti `rug_notif`, `buang_pantau_aktif`). Kembalikan yang cuma fitur TAMPILAN
   (tidak mengubah syarat beli) dan sebutkan di laporan.
5. Setelah restart: banner + `grep Traceback` + hitungan uji (`risk-state`).
6. Baris laporan yang nilainya bisa 0 (target/mcap/pagar) WAJIB kondisional —
   kalau tidak, chat menampilkan "target 0% — DI ATAS" dan "mcap $6,200-$0".

## Kalibrasi cap kenaikan (21 koin nyata, mcap $7k-$30k)
| pagar kenaikan | tembak | menang | winrate | total |
|---|---|---|---|---|
| tanpa pagar | 11 | 6 | 54,5% | +105,6% |
| +20% | 4 | 2 | 50,0% | +62,8% |
| +30% | 6 | 3 | 50,0% | +155,8% |
| +40% | 8 | 5 | 62,5% | +173,4% |
Pelajaran: pagar terlalu ketat **memotong pemenang besar** (WP +120%, TURF +101%
masuk setelah naik 12-22%), jadi winrate-nya justru TURUN. Angka operator
sendiri yang menang — selalu tampilkan tabel ini saat minta keputusan pagar.
