# 3f. BELAJAR DARI LAPANGAN — tiap trade (menang ATAU kalah) jadi parameter
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 3f. BELAJAR DARI LAPANGAN — tiap trade (menang ATAU kalah) jadi parameter

Loop belajar yang wajib ada di bot uji, bukan sekadar jurnal:
1. **Rekam konteks saat ENTRY**, bukan saat tutup: `bias_btc` (komposit), `skor` koin, `rsi`, `atr_pct`, `funding_pct`,
   `vol_rel`, `struct_4h`, `struct_1d`, jam UTC. Tanpa konteks, trade bisa dihitung tapi tidak bisa dijelaskan.
2. Saat posisi ditutup, konteks + hasil (`r`, `pnl_net`, `sebab`) masuk bucket: **arah · skor · RSI · ATR · jam · koin · sebab**
   (tiap bucket simpan `n`, `win`, `wr`, `avg_r`).
3. Ambang pelajaran **relatif terhadap W_BE, bukan angka mati**. Bucket dianggap lemah bila `WR ≤ W_BE + 10 pp`
   dengan `n ≥ 3`, dan kuat bila `WR ≥ W_BE + 25 pp` dengan `n ≥ 4`. Koin **≥2 trade tanpa menang** → blokir sementara;
   arah **≥10 trade & WR < W_BE** → blokir arah; tiap **10 trade** → versi +1 dengan alasan tertulis.
   Ambang tetap 33%/60% hanya benar untuk strategi RR ≥ 2; pada scalp RR 0,4R (W_BE 77%) angka itu meloloskan
   strategi yang sebenarnya rugi — WR 60% masih 17 poin di bawah titik impas.
4. **Adaptasi harus dikonsumsi engine tiap siklus** (`min_skor`, `blocklist`, `arah_block`, `margin_factor`, dan
   `stretch_min_atr` dibaca dari berkas ilmu). Pelajaran yang tidak mengubah perilaku bot adalah buku harian, bukan belajar.
   Uji bahwa jalur ini benar-benar tersambung: ubah satu angka di berkas ilmu → jalankan screener → nilai di keluaran
   harus ikut berubah. Kalau tidak, "adaptasi" hanya tulisan di panel.
5. **Untuk strategi FADE, bucket konteks wajib memuat metrik entry-nya**: `move_atr` (dorongan 8 candle dalam ATR),
   `rsi15`, `stoch15`, `bb_pctb15`. Tanpa itu pelajaran hanya bisa bilang "short kalah", bukan "short kalah karena
   menembak rally yang dorongannya < 0,5 ATR".
6. **Adaptasi ukuran dan ambang, bukan hanya blokir**: WR total < 55% (n ≥ 8) → `margin_factor 0,75`; WR > 75%
   (n ≥ 15) → kembali 1,0; bucket dorongan lemah kalah ≥ 2× → `stretch_min_atr += 0,2` (maks 2,0).
   Batasi kenaikan ambang **maksimal sekali per 3 trade** — tanpa batas ini satu rentetan rugi menaikkan ambang ke
   maksimum dalam beberapa trade dan bot berhenti entry sama sekali.

Pitfall belajar yang sudah menggigit:
- **Pelajaran bucket yang sama harus MENGGANTIKAN yang lama, bukan ditumpuk.** Kunci = teks sebelum `:`; tanpa ini tabel
  menampilkan angka lama (n=3, WR 0%) dan angka baru (n=4, WR 25%) berdampingan untuk bucket yang sama.
- **Backfill konteks posisi yang dibuka sebelum instrumentasi dipasang**, kalau tidak trade itu masuk bucket default
  (mis. `skor 25-40`) dan mencemari statistik yang seharusnya `skor >70`.
- **Uji modul belajar di sandbox**: monkeypatch path `ILMU`/`SKILL`/`REF` ke `/tmp/...` lalu umpankan trade sintetis.
  Tanpa itu, pengujian mengotori statistik asli dan angka win-rate operator ikut berubah.
- Skill hasil generate (`trading/futures-real-market-learning`) **ditulis ulang otomatis** setiap ada pelajaran —
  jangan edit manual; ubah generatornya, bukan hasilnya.
- **Jangan memakai satu nama modul untuk dua hal (path dan data).** `ILMU = "/root/…/ilmu.json"` lalu `ILMU = {}`
  (dict hasil parse) membuat `open(ILMU)` melempar `TypeError` yang ditangkap `except` → fungsi mengembalikan default
  (`trades=0, pelajaran=0`) tanpa error terlihat, dan tabel menampilkan "ilmu kosong" padahal berkasnya berisi.
  Pisahkan `ILMU_PATH` (path) dari `ILMU_DATA` (hasil); setelah wiring, cetak jumlah yang termuat
  (`trades`, `pelajaran`, `min_skor`) — nilai 0/0 pada bot yang sudah trading adalah tanda fallback, bukan data bersih.

Spesifikasi lengkap (bentuk JSON, algoritma, uji sandbox, isi seksi panel): `references/belajar-dari-trade.md`.

