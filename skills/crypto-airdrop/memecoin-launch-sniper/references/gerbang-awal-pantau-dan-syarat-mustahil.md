# Gerbang awal + mode pantau + uji tembak berbayar + jebakan "syarat mustahil"

Konteks: bot `/root/hoodsniper`. Perintah operator yang berulang: "pembelian nomor satu", koin GUGUR
jangan di-scan (scan/notif hanya yang lolos GERBANG AWAL), koin setengah matang jangan dibuang, dan
kalau bisa beli pertama tidak usah nunggu scan wallet jahat.

## 1. Gerbang awal di DEPAN pipeline (bukan di dalamnya)

Syarat (milik operator): punya WEBSITE + punya akun X; umur domain < N bulan; umur X < N bulan;
domain BELUM dipakai CA mana pun; X BELUM dipakai CA mana pun. Gagal = **DIAM** (nol scan gerbang,
nol notif, nol simulasi).

- Jalankan sebagai modul sendiri (`gates/awal.py`) dan sisipkan di kepala `_on_token`, sebelum
  gerbang/scan apa pun. Ini yang memangkas beban server: ratusan koin digugurkan tanpa biaya.
- **Simpan metadata hasil gerbang ke `te.raw["meta"]`** supaya tahap berikutnya (simulasi/gerbang)
  memakai data yang SAMA — kalau tidak, tiap tahap mengunduh metadata sendiri (2,5-8 detik per koin).
- Efek terukur: putusan per koin **0,14-8,3 detik** (sebelumnya 52-65 detik karena semua koin
  dinilai penuh).
- Log pola: `[AWAL] LOLOS <sumber> <SYM> — lolos gerbang awal · web <domain> (<umur> hari) · X @<handle> (<umur> hari) (7.5s)`.

## 2. Mode PANTAU: koin setengah matang JANGAN dibuang

Koin yang lolos gerbang awal tapi belum penuh syarat (pemegang/dana baru tumbuh) diikuti ulang
tiap N detik sampai syarat lengkap → beli; lewat batas (`pantau_maks_sec`, mis. 180s) → baru dicatat gugur.

Klasifikasi syarat (kunci desainnya di sini):
- **MATANG seiring waktu** (boleh dipantau): anti-rug (pemegang/dana/momentum), likuiditas/skor.
- **TRANSIEN** (boleh dipantau): audit "belum terindeks" / "gagal dibaca" (indexer belum siap).
- **VETO KERAS** (jangan dipantau): wallet jahat, web/X dipakai-ulang, freeze/mint authority hidup,
  top holder dominan. Ini temuan nyata, bukan keterlambatan data.

Jebakan yang sudah menggigit: baris penutup `return bool(rinci)` membuat kasus "SEMUA SYARAT LOLOS"
ikut masuk daftar pantau. Bentuk benar = lacak flag (`gagal_boleh_pantau`) dan balikkan flag itu,
bukan keberadaan `rinci`. Uji 7 kasus: 2+67 → pantau · 1+4 "belum terindeks" → pantau ·
"freeze MASIH HIDUP" → tidak · wallet jahat → tidak · web/X reuse → tidak · semua lolos → tidak ·
top holder 78% → tidak.

Gunakan **satu loop pantau** yang: menyimpan kondisi TERBARU tiap cek (`it["terakhir"] = s`) supaya
alasan saat habis akurat, mencatat `n` cek, dan menulis ringkas tiap 5 cek
(`cek ke-5 masih gagal [2,67] liq $0 (mcap $2.951) · ANTI-RUG: cuma 0.00 SOL ...`) — tanpa itu operator
(maupun kita) tidak bisa membedakan "belum sempat" dari "mustahil".

## 3. LEWATI scan wallet jahat kalau kita pembeli #1/#2

Koin baru (`source` di daftar sumber-baru + umur ≤ 60s): daftar wallet jahat belum ada isinya, jadi
menunggu = kalah delay tanpa manfaat. Tandai lewat jalur pembeli-pertama dan buktikan di catatan:
field `detik_jahat = 0.0` (sementara koin lama tetap `detik_jahat` = beberapa detik).

## 4. JEBAKAN KELAS: aturan beli yang MUSTAHIL dipenuhi koin detik-0

Dua temuan dari ratusan koin nyata (`data/sim/gugur.jsonl`):
- **`skor` = 0 di 429/429 koin.** Skor gerbang baru terisi setelah koin matang → aturan
  "beli kalau skor > 70" TIDAK PERNAH bisa benar untuk koin yang baru muncul.
- **`liq` kebaca 0 di 335/429 (78%).** Di pump.fun, likuiditas gaya DEX baru ada setelah koin
  GRADUATE; sebelum itu yang nyata cuma SOL di kurva bonding. Jadi aturan "liq > $2.000"
  praktis mustahil untuk koin baru.

Cara menanganinya (urutan yang benar):
1. **Ukur, jangan nebak**: hitung sebaran (`skor` unik, % liq=0, contoh koin paling dekat beli) —
   itu bukti untuk operator, bukan opini.
2. **Normalisasi likuiditas**: `liq_efektif = max(liq_api, SOL_di_kurva x harga_SOL)`. Angka SOL
   di kurva SUDAH dihitung gerbang anti-rug ("cuma 0,46 SOL likuiditas masuk (mau 0,5)"), jadi
   tidak perlu panggilan jaringan baru. 12 SOL ≈ $2.400 pada SOL $200.
3. **Jangan melonggarkan aturan trading operator diam-diam** — itu keputusan dia. Laporkan
   temuan + rekomendasi + konsekuensi, tunggu GAS, baru pasang.

WHY: bot bisa tampak "jalan normal" (telinga sehat, putusan cepat, nol error) sementara NOL tembakan
terjadi karena syaratnya mustahil. Tanpa mengukur sebaran, kegagalan ini bisa berhari-hari tidak
terlihat dan disalahartikan sebagai "bot lambat".

## 5. Telinga 429 = probe dulu, lalu failover

`api.mainnet-beta.solana.com` kena 429 → pindah primer ke `wss://solana-rpc.publicnode.com`
(probe: 3.633 pesan / 5 detik, ~9 koin baru per 15s), simpan daftar kandidat + blacklist `_mati`
5 menit + failover otomatis. Sehat ditandai `[ear:pumpfun] ❤ SEHAT lewat <endpoint>`.

## 6. Uji tembak berbayar-terbatas (paper trade): modal, pagar, dan progres

Permintaan lazim: "uji tembak pakai uang uji, sekali tembak $X, modal total $Y, jalan sampai N koin".

- **Pagar modal menghitung HANYA posisi yang MASIH TERBUKA:**
  `maks_buka = min(cfg.maks_buka, modal_total_usd // modal_usd)` dan
  `_terpakai = sum(p.modal_usd for p in terbuka())`. Kalau `_terpakai` dijumlahkan dari SELURUH riwayat,
  run berhenti permanen setelah N tembakan (operator menyimpulkan "bot rusak"). Panggil pagarnya di
  awal fungsi keputusan, dan biarkan jalur pantau tetap jalan saat modal penuh.
- **Ukuran posisi direkam SAAT BELI** (`pos.modal_usd`), jadi posisi lama tetap $10 walau config sudah
  $20 — itu benar, bukan bug. Posisi terbuka dari konfigurasi lama akan tutup dengan ukuran lamanya.
- **Perbarui jalur reset dulu, baru ukur**: pagar modal + reset statistik = urutan yang diminta
  operator, dan reset harus dijalankan lewat proses (atau stop → reset → start) karena proses hidup
  memegang state di memori lalu menimpa file yang baru direset. Arsipkan berkas lama ke `backups/`
  sebelum dikosongkan, lalu sebutkan jalur arsipnya.
- **Alat rekap progres (read-only) itu wajib ada** supaya operator memeriksa sendiri tanpa agent
  menunggu-nunggu siklus: n/N tembakan, winrate, PnL, sebab keluar, posisi terbuka, top menang/kalah.
  **Semua angka dibaca dari CONFIG + berkas data** — teks laporan yang meng-hardcode "modal $10 / dari
  $100" langsung berbohong begitu operator mengubah modal, dan operator menagih bukti.

## 7. Operator menulis ULANG daftar syarat beli → tiap aturan jadi SAKLAN eksplisit

Bentuk perintahnya: satu pesan berisi daftar bernomor ("1 Audit … 6 likuiditas di atas $2.500") +
blok aturan jual. Yang benar dikerjakan:

1. Perbarui ambangnya (mis. `min_liq_usd` 2000 → 2500).
2. **Aturan yang TIDAK lagi disebut jangan dibiarkan hidup lewat jalur "OR"** — beri saklan sendiri
   (mis. `aturan7_aktif: false`) dan teruskan flag itu ke SEMUA pemanggil fungsi penyusun syarat.
   Parameter baru diberi default `True` supaya pemanggil lain (dan uji lama) tidak berubah perilaku,
   dan **kedua titik panggil harus diperiksa** (putusan cepat + jalur gerbang) — melewatkan satu titik
   bikin aturan yang "dimatikan" masih lolos di separuh jalur.
3. **Label baris harus menyebut ambang yang EFEKTIF** (`Aturan 6 — likuiditas > $2.500`) dan punya
   varian untuk mode bebas (`Aturan 6 — LIQ BEBAS (uji agresif; syarat 1-5 tetap wajib)`). Label yang
   masih menulis "$2k ATAU (0/0 & skor > 70)" membuat operator menyimpulkan setelannya tidak bekerja.
4. Uji 4 kasus sebelum melapor: liq di atas ambang → lolos · liq di bawah ambang → gagal · mcap/liq 0
   dengan saklan OFF → gagal · dengan saklan ON → lolos. Tanpa ini, "aturan 7 sudah mati" cuma klaim.

**Jebakan angka 0 di parser ambang.** `float(cfg.get("min_liq_usd") or 2000)` menelan `0` yang
sengaja berarti "bebas/uji agresif" dan mengembalikannya ke 2000 — pelonggaran tidak pernah berlaku.
Pakai `2000 if x is None else float(x)` dan periksa `<= 0` sebagai mode bebas. Cari pola `or <angka>`
di SEMUA parser ambang, bukan cuma di saklan on/off: kelas jebakan yang sama sudah dua kali menggigit
di berkas yang berbeda.

## 8. Tujuan notif per-fitur (DM vs GRUP): catat tujuan NYATA, uji lewat panel asli

- **Baris log sukses kirim WAJIB menyebut jenis + id tujuannya**: `[SIM] panel TERKIRIM ke GRUP -1004…
  (msg N)` / `… ke DM 1413… (msg N)`. Baris yang selalu menulis "ke DM" padahal kirimannya ke grup
  membuat operator menyimpulkan routing-nya salah — padahal isi pesan cuma mendarat di tempat lain.
- Tujuan dibaca dari config saat `__init__` → **ganti tujuan = ganti kunci + RESTART** (proses lama tetap
  memegang nilai lama, dan baris banner boot adalah buktinya).
- **Pengirim notif per-fitur jadi objek sendiri**, jangan menumpang jalur notif utama: memindahkan
  notif simulasi DM↔grup tidak boleh menyentuh notif sniper (dan sebaliknya).
- **Skrip uji WAJIB membaca chat dari config, bukan hardcode.** Skrip uji yang meng-hardcode chat id
  "sukses" ke tujuan yang salah — tiga pesan uji mendarat di DM padahal yang diuji adalah grup.
  Bukti sah = baris log dari jalur panel ASLI + `message_id`, bukan balasan `sendMessage` mentah.
- Sampaikan pembagiannya sebagai tabel: fitur mana → tujuan mana, dan tegaskan yang tidak disentuh.

## 9. Membaca hasil uji: jendela waktu keluar mendominasi kalau TP terlalu jauh

Setelah run pendek, baca `sebab` keluar + `puncak` per posisi, bukan cuma PnL:
- Kalau **100% keluar lewat jendela waktu** dan `puncak` jauh di bawah TP (mis. puncak +3,4% / 0,0% /
  +13,1% vs TP +50%), yang salah bukan bot — ambang TP-nya di atas apa yang koin capai. Turunkan TP
  dan/atau tambah trailing, lalu ukur ulang.
- **Keluar lewat jendela BUKAN otomatis kalah**: ia dijual di harga pasar, jadi koin yang masih hijau
  saat jendela tutup tetap menang (mis. +31,2% saat jendela tutup → +$2,46, sementara +2,7% → −$0,29).
  Karena itu laporan wajib memisah `puncak` (sempat hijau berapa) dari `akhir` (harga saat keluar).
- `puncak = 0,0%` = posisi tidak pernah hijau sedetik pun = masuk pas di puncak lonjakan; kelas ini
  yang paling sering jadi kerugian besar, dan itu sinyal gerbang masuk terlalu longgar, bukan sinyal TP.
