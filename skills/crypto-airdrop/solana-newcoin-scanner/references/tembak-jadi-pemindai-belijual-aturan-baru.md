# TEMBAK jadi pemindai /belijual (aturan baru)

## TEMBAK jadi pemindai /belijual (aturan baru)

- Panel `/tembak` (PM2 `tembak`, 8099) sekarang menembak dari `http://127.0.0.1:8113/api/data`,
  bukan sinyal scanner lama. Modul: `app/pindai.py` + `aturan.putuskan_pindai()`.
- Syarat (dicentang di panel): `pil_sinyal_beli` (WAJIB sinyal **BELI SEKARANG** dari /belijual —
  BELI BERTAHAP/TUNGGU PULLBACK/TUNGGU/JUAL ditolak), `pil_skor/pil_skor_min`, `pil_audit/pil_audit_min`, `pil_grafik`
  (bentuk == SEHAT), `pil_bebas_bahaya` (bahaya != BAHAYA), `pil_mcap/pil_mcap_maks`,
  `pil_mcap_min` (minimal mcap masuk), `pil_holder_min` (minimal holders).
- Holder di panel belijual hanya terbaca untuk ~38% koin (`tidak terukur` selebihnya); syarat holder
  DILEWATI kalau angkanya tidak ada — kalau dipaksa wajib, bot tidak akan pernah membeli koin baru.
  Mcap selalu ada (dipakai `harga` = mcap kini di panel), jadi syarat mcap boleh ketat.
- Ukuran/kuota: `pil_ukuran`, `pil_jumlah`, `pil_jeda_tembak`; kuota per sesi dihitung dari
  `pil_t_mulai` (di-set saat reset), bukan COUNT seluruh riwayat.
- Kalau `sumber_pindai=1`, sinyal scanner lama DITOLAK di `mesin.terima` — kalau tidak, jalur lama
  menembak dengan aturan lama dan menembus syarat baru.
- Keluar: `tp_persen`/`sl_persen`/`lepas_detik` opsional (0 = mati); **trailing step** selalu jalan:
  step 10%, kelonggaran 4 step (puncak step 5 → SL step 1), maks step 50.
- **`sl_persen` positif = batas rugi** (`15` dibaca `-15`). Aturan lama hanya jalan kalau
  nilainya negatif — akibatnya koin tertahan sampai −32% walau panel diisi `15`. Selalu normalkan
  `if sl > 0: sl = -abs(sl)`.
- **Aturan “tidak bergerak”**: `gerak_detik` (300 = 5 mnt) + `gerak_min_persen` (30) → kalau dalam
  waktu itu `puncak_pct` belum menyentuh target, JUAL SEMUA. Bukti: posisi puncak +13,1% ditutup
  tepat 300 dtk; posisi dengan puncak +33,9% / +68% dibiarkan hidup.
- Harga masuk diambil dari Dexscreener `priceUsd` (panel hanya memberi mcap, bukan harga/token).

**BUG WARISAN YANG WAJIB DIINGAT:** `store.perbarui_banyak()` menulis parameter dengan urutan
salah `(pid,harga,pct,puncak,step,t)` padahal SQL minta `(harga,pct,puncak,step,t,pid)` → posisi
PAPER tidak pernah update harga (pct selalu 0) dan `puncak_pct` tidak tersimpan sehingga trailing
mustahil. Selalu uji: `store.perbarui_banyak([(pid, 5e-06, 7.5, 8.0, 0, time.time())])` lalu baca balik.

