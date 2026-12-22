# BOT TEMBAK UANG ASLI (`/root/tembak`, PM2 `tembak`, panel :8099 → /tembak)

## BOT TEMBAK UANG ASLI (`/root/tembak`, PM2 `tembak`, panel :8099 → /tembak)
Versi 2: bot bisa menembak dengan **dompet Solana sungguhan**, semua syarat/ukuran/
TP-slip diatur dari panel, panel dikunci pengguna+sandi.

### Modul
- `app/dompet.py` — berkas kunci `data/dompet.json` (mode 600) berisi `alamat`,
  `rahasia_b58`, `rahasia_array`. Dibuat otomatis saat start, **tidak pernah
ditimpa** kalau sudah ada (dana bisa hilang). Kunci privat TIDAK boleh muncul di
  log/panel/chat.
- `app/setelan.py` — semua knob di `data/setelan.json` (mode 600), bacaan di-cache
  1 detik, `dompet_json()` membuang `panel_hash`/`panel_salt` sebelum dikirim ke
  browser. Semua syarat beli/TP dibaca dari sini, jadi ubah aturan = ubah berkas,
  bukan ubah kode.
- `app/eksekusi.py` — beli/jual nyata **lewat Jupiter** (`lite-api.jup.ag/swap/v1`),
  bukan instruksi program pump.fun. Diuji dari VPS: Jupiter punya rute **"Pump.fun"**
  untuk koin masih di kurva (dampak harga $10 ≈ 1,2%) dan **"Pump.fun Amm"** untuk
  yang sudah graduate — jadi satu jalur, tanpa menebak layout akun program.
- `alat.py` (di `$BASE`) — CLI **khusus SSH**: `info`, `alamat`, `jalur <mint> [usd]`,
  `isi`, `tarik <alamat> <SOL|semua>`, `jual <mint|semua> [%]`. Penarikan dana
  SENGAJA tidak ada di panel (satu sandi bocor = dana hilang) dan wajib ketik
  `TARIK` di terminal.

### Kecepatan (terukur di VPS ini)
- **Klien httpx BERSAMA dengan keep-alive** untuk RPC + Jupiter. Bikin
  `httpx.Client()` baru tiap panggilan = jabat tangan TLS baru 120-250 ms.
- `pemanasan()` saat start + tiap 240 detik (benang `panas`) supaya tembakan
  pertama tidak dingin. Terukur: pemanasan Jupiter 74-153 ms, RPC 135-155 ms.
- Jalur beli hangat: **quote 79 ms + swap 119 ms + tanda tangan 0 ms ≈ 198 ms**
  siap kirim; simulasi penuh (termasuk `simulateTransaction`) ≈ 330-450 ms.
- `skipPreflight=1` + `commitment=processed` + `maxRetries=3`; `cu_dinamis=1`
  boleh dimatikan untuk memotong satu perjalanan bolak-balik Jupiter.

### Slippage (angka kerja)
`slip_beli_bps=800` (8 %) dan `slip_jual_bps=2500` (25 %). Slippage beli WAJIB
lebih kecil dari jarak batas rugi (8 % < 10 %), kalau tidak posisi langsung kena
stop. Dampak harga sendiri: $10 ≈ 0,32 %, $50 ≈ 1,58 %, $100 ≈ 3,17 %.
`fee_prioritas_sol=0.002`, `min_sol_sisa=0.02` SOL.

### Pengaman uang (diperiksa SEBELUM kirim)
`mode_asli` (0 = uji), `maks_per_tembakan`, `modal_maks` (total posisi asli
yang terbuka), `maks_tembakan_asli` (kuota), sisa SOL untuk biaya. `_pengaman()`
dipanggil juga di `mesin.terima()` supaya scanner tidak mencatat "dibeli" untuk
koin yang dananya tidak cukup.
- **`RESET SEMUA` DITOLAK kalau ada posisi ASLI masih terbuka** (HTTP 409):
  catatannya hilang tapi tokennya tetap di dompet dan bot tidak akan pernah
  menjualnya lagi.

### Panel terkunci (login)
- Sandi disimpan **PBKDF2-SHA256 200.000 putaran + garam acak** di
  `data/setelan.json`; sandi awal ditulis ke `data/akses_panel.txt` (mode 600)
  dan **tidak pernah dikirim ke Telegram**.
- Cookie sesi `tmb_sesi` = `user.exp.hmac` ditandatangani `data/rahasia_sesi.txt`,
  12 jam, HttpOnly. `/api/data`, `/api/setelan`, `/api/uji`, `/api/jual`,
  `/api/sandi` semua butuh sesi.
- **`pastikan_berkas_sandi()` WAJIB ada**: kalau berkas sandi tidak cocok dengan
  hash tersimpan (pernah kejadian: berkas tertinggal dari proses versi lama,
  isinya `allura` dan login selalu 401) -> sandi baru dibuat & berkas ditulis
  ulang. Tanpa ini bos ku bisa terkunci dari panelnya sendiri.
- **PROKSI `/tembak` di `panel.py` WAJIB meneruskan `Cookie` ke bawah dan
  `Set-Cookie` ke atas**, dan meneruskan status HTTP apa adanya (401 dari gerbang
  login jangan diubah jadi 502) — kalau tidak, halaman hanya berputar di gerbang.
- Batas 8 percobaan login / 5 menit per IP.

### POST /masuk berkunci
Scanner mengirim sinyal dengan kepala `x-kunci-masuk`; nilainya dibaca dari
`/root/tembak/data/kunci_masuk.txt` (berkas dibaca ulang kalau mtime berubah,
`_cache_kunci` di `app/mesin.py` scanner). Tanpa kunci → 403. Ini penting di mode
uang asli: tanpa kunci, orang luar bisa menyuntik sinyal palsu untuk memaksa bot
membeli koin pilihan mereka. Syarat lain: `request_queue_size = 128` di server.

### Jebakan uji
- `simulateTransaction` **butuh dompet berisi SOL**; dompet kosong menghasilkan
  `"AccountNotFound"` padahal jalurnya sehat (rute + quote + dampak harga tetap
  kembali). Jangan simpulkan "jalur rusak" dari galat ini.
- Panel dibuka lewat `http://` → `navigator.clipboard` tidak ada, tetap pakai
  jalur cadangan `document.execCommand('copy')`.
- `muat()` berdetak 1 detik: JANGAN panggil pengisi form setelan dari penyegaran
  berkala. Penanda `SET_KOTOR` saja TIDAK cukup — menulis `input.value` secara
  programatik (tombol cepat $5/$10) TIDAK memicu event `input`/`change`, jadi
  penanda tidak pernah menyala dan penyegaran berikutnya mengembalikan angka lama;
  operator mengalaminya sebagai "setelan bot tidak mau tersimpan/reload". Aturan:
  (a) nyalakan penanda juga di setiap fungsi yang menulis `.value`;
  (b) form hanya diisi saat drawer DIBUKA atau sesudah SIMPAN;
  (c) sediakan tombol "BACA ULANG SETINGAN" untuk membuang editan yang belum
  disimpan (jangan andalkan `muat(true)` sebagai pengisi form).

### RPC pribadi cepat & gerbang sumber
Rincian lengkap + angka sebelum→sesudah ada di
`references/rpc-cepat-dan-gerbang-sumber.md`. Ringkas: batch JSON-RPC wajib
satu-perjalanan, `JEDA_UPSTREAM = 0,12`, lengket ke endpoint tercepat, dan
telinga yang menyetor koin pasti-gugur (Jupiter/Gecko/Dexscreener) dibuang —
dari 17.474 koin/5 menit jadi ~350-660, beban 0,79 → 0,12.

### Panel tembak: akun PANTAU (lihat saja) + tombol pintas
Peran disimpan DI DALAM token sesi yang ditandatangani (`user.peran.exp.mac`),
setiap POST pengubah memakai `_wajib_login(penuh=True)`, dan halaman
menyembunyikan MODE/ON-OFF/SETINGAN + tombol JUAL untuk akun pantau. Detail +
jebakan (nama kolom login `gUser`/`gSandi`, uji lewat proksi) ada di
`references/panel-tembak-akun-pantau.md`.

### Panel 8080: tombol atas, /setingan, status server
Peta rute, model setelan kendali (sumber per-platform + gerbang X/website/mcap/
pemegang/umur), dan blok status server ada di
`references/panel-setingan-dan-status.md`. Jebakan yang wajib diingat: di
`kendali.muat()` DAN `simpan()` hanya kunci `wajib_*` yang saklar — kunci angka
lainnya jangan dikonversi `bool` (holder_min 40 pernah tersimpan jadi 1).

### Jendela rilis & setelan jual bot tembak
Angka lengkap 96 koin rilis + simulasi aturan keluar ada di
`references/jendela-rilis-dan-setelan-jual.md`. Puncak koin rilis terjadi di
**detik 3-6**; hanya ~25% koin di atas harga masuk sesudah detik 3 (median 0%).
Karena itu: masuk <=3-4 detik, keluar <=10 detik, batas rugi nyata, dan WAJIB
"jual menurun" (`turun_puncak`/`puncak_min`) — aturan ini dulu tidak ada.

### JOS (scanner kedua, /root/jos port 8097, proksi /jos)
Jendela & gerbang JOS **dikendalikan panel** lewat `josapp/kendali.py`
(`data/kendali.json`): bawaan `umur_maks_menit=60` (1 jam), `wajib_dexpaid=1`,
`holder_min=45`, `wajib_holder=1`, `wajib_identitas=1`. Panel `/jos` punya blok
SETINGAN + `POST /jos/api/setingan`; koin yang lebih tua dari jendela DIBUANG
(`store.bersih`), bukan cuma disembunyikan.

Dua pelajaran penting di JOS:
- **Telinga cadangan itu wajib.** `WS_URLS` RPC publik
  (`api.mainnet-beta`/`solanatracker`) sedang MENOLAK semua sambungan
  (`InvalidStatus`); dengan satu telinga JOS tidak mendengar satu koin pun dan
  panelnya kosong tanpa galat. Solusi: pasang `telinga_pumpportal.py` (salin dari
  scanner utama) sebagai telinga KEDUA — sudah terbukti hidup.
- **DEX PAID tidak muncul di detik rilis.** Gerbang `wajib_dexpaid` wajib
  di-ULANG, bukan langsung membuang koin: dev membeli boost beberapa menit
  kemudian. Karena itu cabang `"tanpa DEX PAID"` masuk `_tunggu` seperti
  `"pemegang tak terbaca"`. Sumber PAID: `dexpaid.cek()` (daftar global) LALU
  `cek_token()` (panggilan per-koin `info.boosts`/`info.header`, cache 2 menit).
  Daftar global hanya ~30 token per daftar sehingga tanpa sumber kedua hampir
  semua koin ditolak.

Baris audit baru (Kunci Likuiditas, Bundler, Pajak/Fee) ada di
`references/audit-14-baris-dan-bundler.md`.

### Hulu berlangganan QuickNode
Kunci `QN_...` bukan URL: endpoint dibuat lewat Admin API
(`POST /v0/endpoints`, rantai Solana + Robinhood), kuota dibaca dari
`GET /v0/usage/rpc` (`credits_remaining`/`limit`), dan panel STATUS punya kartu
**API TOKEN (QUICKNODE)** yang menandai hulu **KUNCI PRIBADI** vs **NON-PRIBADI**.
Selengkapnya (termasuk 4 jebakan: batas 50 rps dihitung per-item batch, 400
bukan salah endpoint, hulu "kelaparan" karena `gagal` monoton, dan token di
jalur URL) di `references/quicknode-hulu-berlangganan.md`.
Penghitung pemegang: RugCheck dulu, kalau tak terbaca **hitung on-chain** lewat
proksi pribadi 8547 (`getProgramAccounts`, dataSize 165 + memcmp offset 0,
`dataSlice` panjang 0). Ulang periksa tiap 60 s sampai 19 menit supaya koin yang
pemegangnya naik pelan tetap tertangkap.