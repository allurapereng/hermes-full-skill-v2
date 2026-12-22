# Bot uji tembak (uang test) — jalur prioritas SEBELUM notif grup

## Bot uji tembak (uang test) — jalur prioritas SEBELUM notif grup

Folder terpisah `/root/tembak` (venv sendiri, PM2 `tembak`, port 8099, panel di
`http://<ip>:8080/tembak` lewat proksi `web/panel.py`).

- **BOT INI SUDAH EKSEKUSI UANG ASLI** (`app/dompet.py`, `app/eksekusi.py`,
  Jupiter; dompet Solana sungguhan). Jangan pernah menyebutnya paper lagi: setiap
  tembakan mengeluarkan dana nyata dan panel menampilkan saldo/PnL dompet asli.
  Uji perilaku apa pun dengan `mode_asli=0` (mode uji) atau dompet kosong, dan
  sesudah uji SELALU kembalikan mode + saklar bot ke keadaan yang bos ku
  tinggalkan (`POST /api/mode`, `/api/aktif`) — sekali lupa, bot menembak uang
  sungguhan di luar kehendaknya.
- **Kalau nanti disambung eksekusi asli** (pump.fun / PumpSwap / Jupiter): slippage
  **WAJIB lebih kecil dari jarak stop**. Stop di -10% → **slippage BELI maks 8%**.
  Angka umum sniper (10–30%, GMGN malah 30–50%) SALAH untuk bot ini: fill bisa
  mendarat >10% di atas harga yang dilihat bot → posisi sudah menyentuh stop sejak
  detik pertama → rugi pasti tanpa sempat bergerak. Sisi **JUAL justru longgar
  (20–25%)** karena gagal jual lebih mahal daripada jual agak murah (jendela jual
  cuma 12 detik).
- Dampak belanja sendiri kecil (kurva awal 30 SOL, rumus dampak ≈ SOL dipakai / 30):
  beli $10 ≈ 0,32%, $50 ≈ 1,6% (diukur saat SOL $105) — jadi jatah slippage hampir
  semuanya untuk harga yang bergerak antara kutipan dan transaksi mendarat.
- **Kecepatan BUKAN dari slippage**: priority fee (0,001–0,005 SOL/tx), Jito tip
  0,01–0,1 SOL hanya saat peluncuran ramai, RPC bagus (pribadi 8547) + transaksi
  sekali jalan. Fee juga harus dilihat relatif ukuran posisi: pada tembakan $10,
  fee 0,005 SOL (±$0,53) sudah 5% dari posisi — jangan boros fee di tembakan kecil.

- **Jalur prioritas**: `app/mesin.py::_tembak(d)` dipanggil untuk setiap koin yang
  lolos gerbang utama & sudah diaudit, SEBELUM notif grup dikirim. Batas 2,5 detik;
  kalau bot mati, scanner lanjut (notif tidak boleh tertunda). Bot memutuskan
  ukurannya sendiri (`app/aturan.py::putuskan`), scanner hanya menyuplai data audit
  + `sol_curve` supaya harga masuk dibaca sendiri dari rantai.
- **Aturan masuk (versi 5, berlaku)**: SYARAT TEMBAK 1 → $10 = syarat wajib LENGKAP
  (gerbang ✅ + data 4/4 + skor > 29 + nama fresh + Mint/Freeze/Kreator ✅)
  **+ CUKUP SALAH SATU identitas: akun X ✅ ATAU website ✅** — 1 centang = BELI,
  2 centang juga beli; yang tidak boleh hanya kalau TIDAK ADA dua-duanya. Bendera
  `IDENTITAS_DUA_CENTANG = False` di `app/aturan.py` (set `True` kalau nanti mau
  wajib dua-duanya lagi). Website yang sudah dipakai CA lain tetap TIDAK dihitung
  centang. SYARAT TEMBAK 2 → $50 = audit 7–10/10. **Batas bawah audit
  `AUDIT_MIN_TEMBAK = 7`**: audit 6/10 ke bawah DIBUANG (dicek sebelum tier lain);
  kalau audit TIDAK TERBACA (`audit_ok is None`) batas ini dilewati.
- Efek nyata batas audit 7/11: koin yang baru rilis biasanya baru teraudit
  3–6/11 (RugCheck belum punya data holders/LP-nya), jadi hampir semua sinyal
  mental di batas ini dan tembakan $10 jadi jarang — itu konsekuensi aturannya,
  bukan bug.
- **Aturan keluar (versi 6, berlaku)**: trailing step TIDAK dipakai. Naik **+50%** dari
  entri → take profit jual semua (`TARGET_TP`); turun **-10%** → jual semua
  (`TURUN_MATI`); **12 detik** belum mencapai target +50% → jual semua (`JEDA_TARGET`).
  Cek puncak (`puncak_pct`) juga dipakai untuk TP supaya kalau harga sempat menyentuh
  +50% di antara dua putaran pantau target tetap dianggap tercapai. Konstanta lama
  (`JEDA_GERAK`, `NAIK_MIN`, `PUNCAK_SL_ENTRY`, `PUNCAK_SL_30`, `PUNCAK_AMBIL`) masih
  terdefinisi tapi TIDAK dipakai. Bukti live: `JUAL <mint> +0.0% (12 detik tidak
  mencapai target +50%) setelah 12.0s`.
- **Harga MASUK WAJIB punya cadangan Dexscreener** (`mesin._kurva_masuk`): koin yang
  sudah lulus kurva/punya pool tidak lagi punya akun kurva, jadi kalau hanya membaca
  `sol_curve`, SEMUA koin graduate ditolak dengan "harga masuk tak terbaca" — tampak
  seperti peluang sepi padahal koinnya memang tidak pernah bisa dibeli. Urutan benar:
  baca kurva dulu → kalau kosong, `harga_dex_banyak([mint])`.
- **CA di panel tembak bisa diklik → tersalin** (permintaan bos ku): tiap baris koin
  yang dibeli (posisi buka, riwayat selesai, tabel MENANG & KALAH teratas) punya chip
  `📋 <8 karakter pertama>…<4 terakhir>` dengan `title` berisi CA penuh, dan barisnya
  `class="klik"` + `onclick="salin('<mint>')"` → CA penuh masuk clipboard + toast
  "✅ CA tersalin: <CA>". Fungsi: `caChip()`, `salin()`, `caraLama()`, `pesan()` di
  `web/index.html`; datanya sudah ada di API (`_ui_posisi` mengirim `mint`).
- **JEBAKAN clipboard di panel (HTTP biasa, bukan HTTPS)**: `navigator.clipboard`
  TIDAK tersedia di `http://<ip>:8099`, jadi WAJIB ada jalur cadangan
  `document.execCommand('copy')` dengan `<textarea>` tersembunyi. Tambahan lagi:
  `execCommand` butuh **gestur pengguna sungguhan** — klik programatik dari
  `js("...click()")`/evaluasi CDP GAGAL, jadi jangan menyimpulkan "tombolnya rusak"
  dari uji otomatis. Uji yang benar: gulir baris ke tengah (`scrollIntoView`), lalu
  `cdp('Input.dispatchMouseEvent', ...)` pressed+released di koordinat baris (itu
  gestur asli) → toast berubah jadi "✅ CA tersalin". Kalau salin tetap gagal,
  tampilkan CA-nya di toast yang bertahan lama + `user-select:text` supaya bisa
  dipilih manual (jangan cuma kedip lalu hilang).
- **Tiga tombol reset berbeda** (`store.pasang_setelan`): `reset` = buang posisi +
  statistik (modal & maks ke awal); `reset_modal` = set `t_awal_modal` (saldo
  kembali ke modal awal, riwayat tetap, rekap dari garis start baru);
  `reset_winrate` = set `t_awal_winrate` (menang/kalah/winrate dari nol, saldo &
  riwayat tetap). Reset TIDAK menghapus `aktif`, jadi bot tetap menyala.
- **JEBAKAN lama (tetap berlaku)**: `dexpaid`, `mcap_usd`, `liq_usd` dulu hanya
  terisi untuk koin yang LOLOS gerbang 1 (`lolos_g1=1`). Koin DEX PAID yang gugur
  (tanpa domain/X) tercatat `dexpaid=0` sehingga tidak pernah muncul di daftar
  mana pun. Sekarang semua jalur gugur memakai `mesin._pasar_ikut(d)`.
- Tombol jendela 5/20/60/180 menit DIHAPUS; jendela tetap 3 jam (`MENIT = 180`).
- `_mcap_maks()` menghitung mcap TERTINGGI dalam 1 jam / 2 jam pertama sejak
  `t_rilis` (dari cuplikan `hidup` + `koin.mcap_usd`), bukan dari waktu panel
  dibuka — koin yang menembus ambang di 40 menit pertama tetap terhitung walau
  sekarang umurnya sudah lewat sejam.
- **Layout akun kurva pump.fun** (kalau perlu baca mentah): `u64 vtok, u64 vsol,
  u64 rtok, u64 rsol, u64 supply, bool complete` — **vtok DULU**, bukan vsol;
  salah tukar membuat harga meleset 1e11 kali lipat.
- **Harga tick WAJIB lewat header `x-segar: 1`** ke RPC pribadi 8547. Tanpa itu
  `getMultipleAccounts` dikembalikan dari cache 120 detik → harga beku, PnL selalu 0%
  (gejala: keluar dengan 0,00% terus).
- Jeda pantau nyata ~50–350 ms (satu `getMultipleAccounts` borongan untuk SEMUA posisi;
  42 ms saat koneksi sudah hangat). Target 20 ms TIDAK bisa dicapai lewat HTTP RPC —
  kalau perlu lebih cepat, harus langganan push (WS trade pump.fun), bukan polling.
- **Denyut (heartbeat) utas pantau WAJIB ada.** Statistik `baca: 0` TIDAK bisa
  dibedakan dari "utasnya mati" — apalagi saat tidak ada posisi, `_baca()`
  kembali lebih awal sebelum menaikkan penghitung apa pun. Tulis `tick` + `t_tick`
  SETIAP putaran (walau tidak ada pekerjaan), kirim lewat `/api/data`, dan
  tampilkan di panel: "pantau harga ON-CHAIN: HIDUP/MATI · pembacaan N · denyut N ·
  terakhir N detik lalu · dipantau N posisi". Uji: dua pembacaan berjarak ~3 detik,
  angka denyut WAJIB maju (terukur 4102 -> 4716).
- Jebakan yang sudah kena: `_a(k)` menerima KUNCI tapi dipanggil dengan NILAI →
  detik rilis/skor/keyakinan selalu None; dan `simpan_hidup_banyak` urutan kolom
  bergeser (lihat bagian panel).

