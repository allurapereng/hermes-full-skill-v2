# Panel web: dua daftar utama + saklar Telegram

## Panel web: dua daftar utama + saklar Telegram

- **Dua kolom pertama panel (aturan terbaru bos ku)** — GANTI daftar MCAP/holder:
  kolom 1 **“🟢 LOLOS LAYAK BELI · audit ≥ 5/11”** = SEMUA koin SOLANA yang auditnya
  minimal **5 dari 11** cek; kolom 2 **“🔴 KOIN GAGAL LOLOS · bukan 5/11”** = sisanya
  (tidak lolos gerbang utama / tidak punya audit 5/11). Syarat DEX PAID, holder > 500,
  dan ambang mcap $400rb/$800rb **DIHAPUS** dari syarat tampil. Satu konstanta saja:
  `AUDIT_LULUS_MIN = 5` di `web/panel.py` (`audit_lulus()`; kolom 2 = komplemennya).
  `MCAP_CALON`/`MCAP_MASA_DEPAN`/`HOLDER_MIN` masih ada tapi HANYA dipakai penyegar
  audit untuk memilih siapa yang didahulukan diaudit.
- **JEBAKAN PENTING**: `holders` adalah HASIL audit (RugCheck/audit pribadi), jadi
  penyaring antre audit (`mints_daftar_baru`) TIDAK BOLEH mensyaratkan nilai yang
  baru terisi SESUDAH audit (mis. `holders > 500`) — kalau disyaratkan, koin kandidat
  tidak akan pernah diaudit dan daftarnya kosong SELAMANYA. Antre audit disaring dari
  data yang SUDAH ada (mcap, `lolos_g1`), lalu hasil audit yang dipakai di DISPLAY.
- **Angka di judul kolom WAJIB dari `stats.lolos`/`stats.gagal`** (jumlah sebenarnya),
  bukan `DATA.lolos.length` — payload dipotong 400 per daftar, jadi tanpa itu kolom 2
  selalu menampilkan “400” padahal koin gagalnya ribuan.
- Isi tabel `koin` = semua koin yang diproses scanner (gugur pun tersimpan karena
  `_pasar_ikut`), jadi "scan semua koin tanpa filter" tidak perlu koin lolos gerbang.
- `audit_daftar_paksa(maks=8)` dipanggil `_penyegar()` tiap `SEGAR_DETIK` (30 s)
  untuk mengisi/menimpa angka audit kandidat; `mints_daftar_baru` membatasi
  antreannya. Kalau ingin daftar cepat terisi, jalankan `audit_daftar_paksa(8)`
  beberapa putaran manual.
- **“Audit yang lulus” diukur dari data HIDUP, bukan dari puncak.** Chip audit panel
  dipakai `_d_audit()` dan membaca `kini`/`liq_kini` (cuplikan harga terbaru) +
  mint/freeze/creator/domain/X/`lp_ratio` yang tersimpan. Jadi koin yang lolos gerbang
  kandidat karena puncak mcap-nya tinggi tapi harganya sudah jatuh (mis. mcap puncak
  $443rb → sekarang $3rb) akan gagal audit dan TIDAK tampil. Itu memang benar: koin
  yang sudah mati bukan “calon jós”. Jangan bingung kalau jumlah kandidat mcap jauh
  lebih banyak daripada yang tampil.
- **`audit_daftar_paksa` WAJIB menyimpan SEMUA field yang dipakai chip audit**
  (`mint_off`, `freeze_off`, `creator_kontrak`, `t22`, `lp_ratio`, `holders`, …).
  Dulu hanya holders/lp/liq yang disimpan → kandidat tampak ❌/❔ semua dan tidak ada
  yang bisa mencapai 7/11 walau koinnya bersih.
- **Kolom `t22` (token-2022?) di tabel `koin`** ditambahkan supaya baris Token Program
  bisa membaca SPL klasik vs Token-2022. Tanpa kolom ini `_d_audit()` tidak punya
  `t22` → baris itu selalu “tak terbaca” (❔) → setiap koin kehilangan 1 poin audit
  selamanya. Kalau menambah kolom ini di DB lain: `ALTER TABLE koin ADD COLUMN t22
  INTEGER` + masukkan `t22` ke tuple kolom di `app/store.py::simpan_koin` (kalau tidak,
  nilainya dibuang diam-diam karena INSERT hanya memakai kolom yang terdaftar).
- **Saklar notifikasi Telegram** `tele` di `data/kendali.json` (helper
  `kendali.tele_aktif()` / `set_tele()`): `app/panel.py::api()` melewati SEMUA
  metode kirim (sendMessage/editMessageText) dan `mesin` tidak mengantre notif —
  scanner + panel web tetap jalan, pembacaan getUpdates tetap hidup. Bisa
  diubah dari panel web: `POST /api/tele {"on": false}` (tombol di header).

