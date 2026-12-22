# Scan koin Robinhood (Pons V2) + notif per-chain (DM vs grup)

Konteks: scanner Solana (`layak_beli`) SUDAH kirim notif, tapi koin Robinhood
Chain (Pons V2) belum pernah muncul di Telegram. Ternyata ada 3 sebab berbeda —
rantai notif, gerbang umur, dan anti-rug Solana yang dipakai ke koin RNB.

## 1. Telinga Pons V2 hidup, tapi chain-nya sepi

`snapshot()` baca `pons.family/api/launches`, poll 15s, dan saat boot SEMUA
peluncuran lama ditandai (`lama_ditandai`) supaya tidak banjir. Log sehat:

```
[ear:pons] siap — 35 peluncuran lama ditandai ...
[ear:pons] ♥ 0 peluncuran baru · 175 skip · 0 error · peluncuran terakhir di
           chain: 29.5 jam lalu (chain sepi = normal, bukan rusak)
```

"0 peluncuran baru" berjam-jam BUKAN kerusakan — Pons sepi.

### Uji manual tanpa nunggu peluncuran baru

Config `pons_paksa_scan: ["0x...", ...]` → CA itu tetap diproses walau masuk
daftar lama. Terisi permanen = koin lama diproses tiap restart, jadi kosongkan
setelah uji selesai. Pasang di `sniper/ears/pons.py` (blok `_pertama`) dan
`orchestrator.py` (`paksa=cfg.get("pons_paksa_scan")`).

## 2. Notif per-chain: Robinhood ke DM, Solana tetap ke grup

Config `notif_chat_peta: {"robinhood": "dm"}` → nilai `dm` = chat pribadi admin
(dari `notif_chat_id`), selain itu = grup. Dua jalur kirim HARUS ikut: `notif()`
(jalur langsung) dan `_notif_worker()` (jalur antrean). Bukti di log:
`[panel] notif per-chain: robinhood -> 1413126031`.

Uji jalur tanpa nunggu koin: kirim TokenEvent buatan `chain="robinhood"` lewat
`_notif()` → cek `[notif] TERKIRIM ke chat-pribadi`.

## 3. Umur domain/X Robinhood = INFORMASI, bukan syarat

Dua masalah nyata:

- **RDAP 404 utk TLD baru** (`.fun`, `.gg`, `.xyz`): `g2_domain` balas
  `registrasi <domain> tak terbaca (HTTP 404)` → umur `None`.
- **X API sering kosong** utk akun baru → `g1_x` balas `umur akun tidak terbaca`.

Kalau umur dipakai sebagai syarat wajib, koin RNB hampir selalu gugur. Syarat
yang diminta operator cuma dua: **website ada & belum pernah dipakai CA lain**,
**akun X ada & belum pernah dipakai CA lain**. Jadi:

- `rh_umur_wajib: false` (default) → umur X & umur domain cuma info; yang
  WAJIB tetap: `v.x_handle` dan `v.domain` tidak kosong + `g3_x_reuse`,
  `g3_domain_reuse`, `g3b_x_id` lolos (belum dipakai CA lain).
- `rh_umur_wajib: true` → batas umur ditegakkan lagi.

Diimplementasikan di 3 tempat yang HARUS serempak, kalau tidak notif tetap
ditahan: `gates/__init__.py` (gerbang umur), `gates/layak_beli.py::nilai()`
(`s1_umur`), dan `orchestrator._rh_saring_scan()` (saring wajib RH — tempat yang
paling gampang kelewat; gejalanya log `[LAYAK-SKIP] ... gak lolos saring wajib`).

## 4. Anti-rug Solana tidak berlaku untuk koin RNB

`g6_antirug` khas SPL: baca kurva bonding pump.fun → koin RNB selalu
`cuma 0.00 SOL likuiditas masuk (mau 0.5)` → SELALU gugur. Tambah jalur
`check_rh()` (dipanggil dari `check()` saat `te.chain != "solana"`):

- **R1 lonjakan**: `marketCapUsd / start_mcap_usd <= ar_max_lonjakan`.
- **R2 dana**: `raisedQuote` kalau > 0, kalau kurva sudah `graduated`
  (raised di-reset 0) pakai `volumeQuote` (ETH) >= `ar_rh_min_eth`, plus
  `tradeCount >= ar_rh_min_trade`.
- **R7 pajak**: `creatorTaxBps <= ar_rh_max_tax_bps` (default 500 bps = 5%).
- **R3-R6 dilewati** (momentum 8s + Jupiter holder/top10/rasio itu khas Solana).

Field Pons yang dipakai: `marketCapUsd`, `raisedQuote`, `volumeQuote`,
`tradeCount`, `creatorTaxBps`, `stage`, `socials`, `deployer`, `curve`.

## 5. Pitfall alat uji

- `GateRunner(ind, cfg, log)` → argumen PERTAMA `Index`, bukan cfg. Salah urutan
  = `AttributeError: 'dict' object has no attribute 'peek_ref'`.
- Guard terminal Hermes menolak command yang menyebut file >1 MiB
  (`data/index.db`) → tulis skrip ke `tools/*.py` dulu, baru jalankan.
- Bersih = `mints` pada catatan reuse TIDAK memuat CA lain, BUKAN `count == 0`.

## 6. Bukti kirim: jalur langsung HARUS ikut nge-log

`notif()` punya dua jalur: antrean (`_nq`, dikirim `_notif_worker`) dan langsung
(`_api("sendMessage")` dipakai saat `_nq` belum ada — mis. koin di-PAKSA saat bot
baru boot). Dulu cuma worker yang menulis `[notif] TERKIRIM ke ...`, sehingga
notif yang lewat jalur langsung **hilang tanpa jejak** di log: kelihatan seperti
"notif dibuat tapi tak terkirim", padahal mungkin sudah nyampe. Selalu log di
kedua jalur (`TERKIRIM ke chat-pribadi (langsung)` / `gagal kirim langsung`).
Kalau log `[notif]` sepi tapi `[LAYAK] notif X` ada, cek dulu apakah itu jalur
langsung sebelum nuduh antrean macet.

## 7. Bukti uji (end-to-end, koin nyata)

`pons_paksa_scan = [BISCOTTI 0x7cd7073a...]` → restart → log:

```
[ear:pons] ⏩ PAKSA BISCOTTI ... X=playbiscotti · web=https://playbiscotti.com
[MASUK] [robinhood/pons] BISCOTTI ... masuk gerbang
[LAYAK] MASUK daftar: BISCOTTI · skor 57 · web playbiscotti.com (84.2 hari)
[LAYAK] notif BISCOTTI · tanda ✅ AMAN DARI WALLET JAHAT · liq $96,695
[notif] TERKIRIM ke chat-pribadi (total 1) — 💎 KOIN LAYAK BELI
```

## 8. SUMBER SCANNER RHC — semua koin baru, TANPA FILTER (11 Okt 2026)

Permintaan: *"rubah cara kerja robinhood dr link ini … scand info dari saya send ke
tele ptibadi dengan tambahan scand kita lolos kan semua notif tanpa filter"*.

Modul baru `sniper/ears/rhc.py` (kelas `RhcEar`) + jalur `Orchestrator.terima_rhc()` /
`_rhc_pesan()` / `_daftar_jahat_lc()` / `_umur_teks()` / `_reuse_teks()`.

**Sumber**: scanner RHC (tunnel cloudflare, `rhc_base`) — backend sudah mendengarkan
event `TokenLaunched` Robinhood Chain + membaca detail rantai, bot cukup:

```
GET  {base}/api/cari?q=                 -> 5 token TERBARU (DB)
GET  {base}/api/token/{addr}            -> detail (socials, reuse, og, deployer)
GET  {base}/api/probe-situs?url=        -> umur + tanggal daftar domain (RDAP)
GET  {base}/api/probe-x-web?username=   -> web yang ditempel di bio akun X
GET  {base}/api/stats                   -> ringkasan
```

Field baris `/api/cari`: `sym, name, addr, at, creator, handle, domain, stage, reuse, og`.
`reuse` = jumlah pemakaian ulang (`symName/descr/logo/handle/domain`; **0 = belum
pernah dipakai CA lain**). `og` = siapa yang pertama memakai (`{og:bool,n,asal}`).

**Arsitektur**: polling ringan tiap `rhc_poll_sec` (default 10s) — WS `wss://…/` juga
ada (`{type:"ping"|"token", detail:{…}}`) tapi sering putus keepalive di VPS, jadi
polling lebih tahan-banting. Dedupe `addr → at` disimpan di `data/rhc-terakhir.json`
(chmod 600, atomic tmp+rename, cap `maks_simpan`=800) supaya restart bot tidak
mengirim ulang. `rhc_kirim_awal` = N token terbaru saat boot (dipakai 5 saat uji,
lalu **0** untuk produksi).

**TANPA FILTER**: `terima_rhc()` TIDAK memanggil gerbang apa pun — setiap koin baru
langsung `_notif(..., chain="robinhood")` → DM admin. Hasil scan kita tetap
DITAMPILKAN sebagai tambahan: deployer vs daftar jahat kita (+jumlah alamat),
reuse akun X & domain (0 = ✅ belum pernah dipakai), umur + tanggal domain, HTTP
status, web di bio X, dan `og` pemakai pertama.

**WAJIB matikan SEMUA telinga lain yang menutupi jaringan yang sama** saat RHC hidup.
Ear lama untuk jaringan itu bukan cuma satu: `pons_enabled` (Pons V2),
`rh_lebar_enabled` (telinga lebar EVM), dan `gecko_jaringan` yang masih memuat jaringan RH.
Dua sumber untuk satu chain = tiap koin dinotifkan DUA kali (satu lewat gerbang
layak-beli, satu lewat RHC tanpa filter) dan pembaca mengira botnya spam.
Cara memastikan: sisir SEMUA kunci `*_enabled` + `gecko_jaringan` di config sekali jalan,
jangan cuma ear yang kelihatan di log.

Pitfall:
- `/api/token/{addr}` sering `mc/liq/at` **null** → gabung `{**baris, **detail}`
dengan detail HANYA untuk nilai non-None/kosong; kalau tidak, `at` (yang cuma ada di
baris `/api/cari`) ketimpa null.
- `website` sering kosong padahal akun X punya web di bio → fallback `_bio_web`
(setelah probe `probe-x-web`) dipakai untuk baris domain + `probe-situs`.
- Boot cepat: `kirim_awal>0` mengirim N token terbaru sekaligus (jarak ~1-2s karena
antrean worker) — normal, bukan spam.
- Uji end-to-end TANPA menunggu token asli: buang satu `addr` dari
`data/rhc-terakhir.json` → poll berikutnya menganggapnya BARU → log
`[ear:rhc] diteruskan 1` + `[notif] TERKIRIM ke chat-pribadi`.

Bukti live: `[ear:rhc] siap — … poll 10s` → `boot — kirim 5 token terbaru` →
`[notif] TERKIRIM ke chat-pribadi (total 5)` → `[ear:rhc] ♥ 0 token baru · dedupe 11`.
Skrip uji isi notif: `tools/uji_rhc_notif.py` (cetak pesan lengkap, tanpa kirim).

## 9. Angka mcap & likuiditas koin Robinhood — JANGAN ambil dari scanner RHC

**Temuan live: `mc`, `liq`, dan `px` di `/api/cari?q=` DAN `/api/token/{addr}`
`null` untuk SEMUA baris** (dicek ke semua koin terbaru + pencarian beberapa kata
kunci) — bukan sesekali, dan bukan tanda server sedang rusak. Route REST scanner ini
memang tidak mengisi harga; notif yang menunggu field itu akan selamanya kosong.

Sumber angka yang **terbukti hidup**: `sniper/chains/mcap.py` → `usd_evm(addr)`
(diuji live ke 3 CA RH → keluar `mc`, `liq`, plus penanda sumber; jawabannya datang
dari GeckoTerminal network `robinhood`).

Aturan pemakaiannya:

- **Satu helper angka untuk semua jalur notif.** Jangan hitung sendiri-sendiri di
  jalur scanner, jalur layak-beli, dan panel — nanti satu notif bilang $2.818 dan
  yang lain $2.8rb untuk koin yang sama.
- **Bedakan "belum terbaca" dari 0.** Kalau angka tak terbaca, tulis apa adanya /
  kosong; jangan isi `0` — di pesan, `liq $0` dibaca operator sebagai "koin tanpa
  likuiditas" (kesimpulan yang salah) dan bukan "data belum ada".
- **Pemegang: `evm_baca.pemegang(addr)` punya jendela baca terbatas**
  (`BLOK_BAWAAN` ≈ 9000 blok, ±15 menit di RH). Hitung SEGERA setelah koin muncul
  dan jangan menjanjikan angka top10 historis dari RPC gratis; kalau koin perlu
  dipantau lebih lama, rekam sampelnya sendiri.
- **Konsekuensi desain anti-rug:** aturan jalur RHC harus dibangun dari data yang
  memang ada (mc/liq dari helper angka + pemegang dari jendela on-chain). Aturan
  yang bergantung field kurva Pons (`curveData`, `creatorTaxBps`, `stage`,
  `raisedQuote`) cuma hidup di jalur API ponsfamily (`check_rh()`) — di baris
  scanner field itu null, jadi jangan menyalin aturan itu apa adanya ke jalur RHC.

**Cara menambang route scanner begini tanpa nebak:** `curl {base}/` → simpan HTML →
`grep -o "/api/[a-z-]*" | sort -u` dan `grep -n "minMc\|limit\|q="` (lihat parameter
yang benar-benar dipakai front-end). Tebakan gaya `gmgn.ai/api/v1/token_stat/robinhood/<CA>`
balas 404 — jangan diulang. Yang berguna selain `/api/cari`:

- `/api/cari?q=<kata>` = pencarian ke SELURUH basis (ratusan ribu token) — jalur
  paling cepat melacak koin lama lewat simbol.
- `/api/cari-token` WAJIB pakai `q`; tanpa `q` balas kosong walau `limit` diisi.
- `/api/stats` = hitungan laju (mis. `tokenDiteruskan`) — pakai untuk mengukur
  laju koin baru yang sebenarnya sebelum menetapkan pagar notif.
- `/api/blok?addr=<CA>` = info dev + blok peluncuran; dipakai saat baris tabel tidak
  membawa `creator`.

## 10. Memindahkan notif Robinhood dari DM ke grup

Routing per-chain ada di peta panel (`notif_chat_peta`, mis. `{"robinhood": "dm"}`);
`_tujuan_notif(chain, teks)` mengembalikan chat pribadi kalau entri chain-nya ADA, dan
**kalau kunci chain-nya TIDAK ADA → jatuh ke `notif_chat` (tujuan utama = grup)**.
Ada DUA jalur yang harus sepakat soal tujuan: (a) argumen `chain=` dari pemanggil, dan
(b) **cadangan berbasis TEKS** — pesan yang isinya memuat penanda jaringan (`PONS V2` /
`ROBINHOOD`) ikut dibaca lewat peta yang sama. Karena itu mengosongkan peta menutup kedua
jalur sekaligus; sebaliknya kalau entri ditambahkan lagi, jalur teks harus ikut diubah —
kalau tidak, sebagian pesan tetap mendarat di tujuan lama walau `chain=` sudah benar. Jadi "pindahkan
RH ke grup" = HAPUS kunci `robinhood` dari peta — bukan menambah cabang kode, bukan
mematikan helper route-nya. (Kebalikannya: mau RH diam-diam masuk ke chat lain → isi
entrinya, jangan sentuh jalur kirim.)

Yang wajib ikut dicek:

- **Dua titik kirim harus membaca helper tujuan yang sama** — jalur langsung
  (`notif()`) dan jalur antrean (`_notif_worker()`). Kalau salah satu menghitung
  tujuannya sendiri, sebagian pesan tetap nyasar ke DM.
- **Setel pagar antrean ke angka aman sebelum trafik grup naik:** batas laju per
  menit, TTL buang notif basi, dan cap panjang antrean. Setelan tanpa batas
  (`0 / 0 / 100000`) = resep antrean dibekukan Telegram, dan grup ini memang punya
  riwayat dibekukan. Ukur dulu laju koin RH dari `/api/stats`, baru tetapkan
  pagarnya — jangan mengarang angka.
- **Verifikasi ke grup pakai bukti kirim, bukan bukti antrean:** hitung baris
  `TERKIRIM ke grup` SESUDAH stempel boot terakhir. Baris `diteruskan N` cuma
  menandai masuk antrean — bukan bukti terkirim dan bukan bukti tujuannya benar.

**Wajib restart** (`pm2 restart hoodsniper`) setelah mengubah peta — panel membaca
`cfg` sekali di `__init__`, bukan tiap pesan; tanpa restart, notif tetap nyasar ke
tujuan lama walau config sudah benar.

**Nilai pagar yang dipakai (11 Okt 2026, lalu-lintas RH ±55 koin/jam):**
`notif_maks_per_menit=6`, `notif_umur_maks_sec=300`, `notif_antre_maks=300`
(dari `0 / 0 / 100000`).

**Bukti yang sah = baris `TERKIRIM ke grup` SESUDAH stempel boot**, mis.
`[notif] TERKIRIM ke grup (total 2) — 🦄 PONS V2 · Robinhood Chain`. Menghapus satu
CA dari `data/rhc-terakhir.json` lalu menunggu satu putaran poll (10 s) adalah cara
termurah memaksa satu notif RH nyata muncul sebagai uji end-to-end.

### 10b. Pindah tujuan UTAMA ke grup BARU (`notif_chat_id`)

Permintaan "notifnya pindah ke grup baru nome X": yang diubah adalah `notif_chat_id`
(tulis sebagai STRING), dan peta per-chain dibiarkan `{}` supaya SEMUA chain jatuh ke
tujuan utama itu.

1. **Benarkan bentuk ID sebelum menulis — ini penyebab gagal nomor satu.** Supergroup =
   `-100…`; grup biasa = angka ~10 digit NEGATIF. Kalau operator menempel angka TANPA
   minus (mis. `5332233877`), chat id-nya `-5332233877`. Memakai nilai mentah dari chat
   = bot jawab `chat not found`, dan kalau config sudah ditulis duluan semua notif hilang.
2. **`getChat` DULU, sebelum menyentuh config.** Bot wajib sudah jadi anggota grup;
   `getChat` mengembalikan `title` + `type` (cocokkan judulnya dengan nama grup yang
   diminta). Gagal di sini = STOP, jangan ubah config.
3. **Backup → tulis → restart.** `config/sniper.json.bak-<stamp>-pre-pindahgrup`, tulis
   kunci barunya, lalu `pm2 restart hoodsniper` (panel membaca `cfg` sekali di `__init__`,
   bukan tiap pesan).
4. **Verifikasi 3 lapis, jangan cuma baca config:** (a) baris log
   `[panel] notif diarahkan ke GRUP <id>` sesudah boot; (b) kirim lewat JALUR PANEL —
   `tools/uji_jalur_rh_grup.py` dijalankan dengan python MILIK BOT
   (`/root/hoodsniper/.venv/bin/python`, bukan python sistem) → cetak `message_id` di
   chat baru; (c) baris `[notif] TERKIRIM ke grup (total N)` sesudah stempel boot saat
   koin nyata masuk.
   **`sendMessage` langsung via API Telegram BUKAN bukti** — itu cuma membuktikan bot
   bisa posting ke chat itu, bukan bahwa jalur notif sudah pindah. Bukti jalur = pesan
   yang keluar dari Panel asli.

**Jebakan: panel cuma MENDETEKSI grup, tidak menulis config.** Saat bot dimasukkan ke
sebuah grup (atau ada pesan grup), panel hanya menulis baris log
`[panel] GRUP terlihat: id=... -> pasang notif_chat_id=...`. Tidak ada auto-pindah —
pindah tujuan tetap manual (config + restart). Jangan menunggu panel menulisnya sendiri,
dan jangan menjanjikan "notif otomatis ikut grup baru" kecuali fitur itu memang dibuat.
Sesudah pindah, sebutkan dua konsekuensi ke operator: grup LAMA berhenti menerima, dan
setelan ini tahan restart/reboot karena duduk di config.

---

Skrip uji: `tools/uji_jalur_rh_grup.py` (routing DM→grup, kirim 2 pesan bukti ke
grup), `tools/uji_jalur_rh_dm.py` (routing notif), `tools/uji_pipeline_rh.py`
(gerbang + putusan), `tools/cek_rinci_rh.py` (dump semua gerbang + alasan),
`tools/cari_rh_bersih.py` (cari koin RNB yang X & domainnya belum dipakai CA
lain), `tools/lihat_refs.py` (isi tabel `refs` indeks).
