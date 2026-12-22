# Registrasi pintu x402 — bentuk payload, kuota, status verifikasi

## Tempo: hitung beban per putaran sebelum menyalakan loop

Sebelum menyalahkan pintu, hitung apa yang kita kirim: **pintu × endpoint = kiriman per putaran**. Sapuan
borongan 15 pintu × 91 rute = 1.365 POST; dengan jeda 45 menit itu ≈ 43.000 POST/hari, dan mayoritas dibalas
`429` sehingga tidak mendaftarkan apa pun. Tempo yang dipakai sekarang (semua resumable, berhenti sopan di
`429`, berhenti sendiri bila 3 putaran berturut tanpa kemajuan):

| Loop | Tempo | Alasan |
|---|---|---|
| sapuan semua pintu (`daftar69`) | 3 jam | 1.365 kiriman/putaran; lebih rapat = `429` massal |
| x402dash | 3 kiriman / 60 menit | batas mereka 5/jam; 3 per 15 menit = 12/jam → 7/jam terbuang |
| x402apis | 6 produk / 30 menit | batas ±13/jam |
| UVD | batch 8 / 60 menit | mereka menolak setelah beberapa kiriman berturut |
| katalog penyemai (UVD/Dexter/Questflow) | sekali jalan | menerima borongan; tak perlu dicicil |

**State disimpan per (pintu × slug) — pakai penuh, dan jangan kirim ulang yang sudah beres.** Berkas state berbentuk
dict bersarang (kunci atas = pintu, di dalamnya satu kunci per slug). Yang boleh dikirim ulang hanya slug berstatus
belum-sukses; sisanya dilewati. Tiga pemborosan yang terukur beserta aturannya:

1. **`409` / "already registered" / "already listed|indexed|pending|exists" = SUKSES.** Kalau status ini dicap gagal,
   slug itu dikirim ulang tiap putaran selamanya (terukur 148 kiriman terbuang dari 1.500 ≈ 10%). Periksa frasa
   "already" SEBELUM memeriksa kode HTTP.
2. **Cooldown per pintu setelah `429`, disimpan ke berkas.** Default 3 jam; pintu berbatas per jam (5/jam, 10 per 24 jam)
   6 jam. Putaran berikutnya MELEWATI pintu itu dan mencatatnya sebagai `cooldown`, bukan gagal — tanpa ini sapuan
   terjadwal tetap menabrak pintu yang baru saja menolak (terukur 124 tabrakan `429`).
3. **Pintu yang sudah tuntas (semua slug sukses) otomatis dilewati** — menyapu ulang pintu tuntas = 6 pintu × 91
   kiriman terbuang per sapuan.

**Pemantau baca-balik punya aturan yang sama:** pintu yang gagal 3× berturut (mis. `500` terus) dibekukan 6 jam,
kalau tidak host yang sedang mati dipanggil tiap putaran. Dan **interval pemeriksa kesehatan harus adaptif** —
sehat 30 menit, gagal 5 menit; interval tetap 10 menit membakar 3× panggilan saat semuanya normal.

### Baca-balik: arti angka per pintu (jangan bandingkan apel dengan jeruk)

| Pintu | Yang dihitung | Contoh sehat |
|---|---|---|
| payai Bazaar `?payTo=<wallet>` | jumlah resource unik | 121 (katalog 91 + rute lama/gratis) |
| UVD `?q=<host>` | jumlah rute tampil | 101 |
| x402dash `/v1/providers` | **SATU baris PROVIDER**, bukan per rute | `1` = kita terdaftar, wajar |
| market402 `/optin.json` vs `/verified.json` | opt-in vs badge terverifikasi | opt-in ratusan, verified `0` sampai probe mereka jalan |
| settled `/v1/seller-record?wallet=` | `endpoints.live` | 5 |
| minia2a `/api/v1/services` | layanan `active/live` | `0` selama review manual |
| x402apis | **tidak ada API daftar JSON** (halaman SPA) | jangan ukur lewat `GET` JSON |
| dexter `/api/x402/resources` | katalog mereka | `500` = outage mereka, bukan kegagalan kita |

Aturan: **hitung penemuan dari jawaban server, dan tulis apa adanya bila sebuah pintu tidak bisa dibaca**
(`500`/tanpa API). Laporan yang mencampur "provider" dengan "rute" membuat kemajuan tampak mundur padahal
tidak.

## Audit bot sendiri: siapa yang membuang kuota API

Sebelum menambah mesin, periksa mesin yang ADA: `pm2 jlist` (nama + status + exec_path) lalu `ps -eo pid,etime,args`
untuk proses non-PM2, dan untuk tiap skrip cari host API + `sleep`/`INTERVAL` di kodenya. **Kelompokkan daftar proses
per nama skrip** — dua salinan skrip yang sama = panggilan ganda untuk pekerjaan yang sama, dan itu harus dimatikan
sampai tinggal satu (matikan lewat PID dari pemindaian `/proc`, jangan lewat pencocokan pola). Lalu hitung
**panggilan/hari = 86400 / jeda × jumlah panggilan per putaran** dan tandai yang memanggil API berbayar/berkuota
(RPC, GMGN, LLM, gambar) lebih sering daripada kebutuhan datanya. Yang terbukti boros di lapangan: pemantau
on-chain tiap 60 dtk (`eth_blockNumber` + `eth_getLogs` per siklus) dan sapuan pintu tiap 45 menit; keduanya
diturunkan (180 dtk dan 3 jam) tanpa kehilangan fungsi. Pisahkan juga **API berbayar** (LLM, gambar, RPC kredit)
dari **HTTP gratis tapi berkuota** (direktori): yang kedua tetap boros karena `429` membakar kesempatan daftar.

## Tabel pintu (yang menerima submit per URL)

Dirujuk dari langkah 7 SKILL.md. Isinya: bentuk payload yang DITERIMA tiap pintu, kuota/pagar yang wajar, arti
status balasannya, dan pola percobaan ulang. Tujuannya agar tidak menghabiskan waktu menebak field atau menyimpulkan
"pintu gagal" padahal cuma kuota/probe tertunda.

## Tabel pintu (yang menerima submit per URL)

| Pintu | Panggilan | Field wajib | Balasan sukses | Pagar |
|---|---|---|---|---|
| settled.tools | `POST /v1/submit` | `url` | 202 masuk antrean | **20 URL baru/hari** → `429 {error:submit_quota}`, reset 00:00 UTC |
| 402index.io | `POST /api/v1/register` | `url`, `name`, `protocol:\"x402\"` | `201` + `service.id` | "pending review" sampai domain diverifikasi |
| agent402.tools | `POST /api/index/register` | `origin`, `url`, `name`, `description` | `200` | — |
| connskill.com | `POST /v1/directory-submit` | `url`, `description`, `price`, `category`, `contact` | `200 {ok:true,id,status}` | `x402Verified` true hanya setelah probe 402 lolos |
| hive402 | `POST /api/public/list` | `url`, `name`, `description` | `201 {verified:true}` setelah probe | verifikasi otomatis (cocokkan 402 hidup) |
| market402.com | `POST /submit` | **`resource`** (bukan `url`), opsi: `contact`, **`paid_probe_optin:true`**, **`max_probe_usd`**, `declared_price_usd`, **`sample_input`** | `200 {ok:true, message:"Queued…"}` + `instant_check.ok` | salah nama field → `422 invalid_input` yang menyebut field hilang; baca-balik: `/optin.json` (daftar opt-in) & `/verified.json` (badge/skor) |
| payapi.market | `POST /api/agent/submit-listing` | cukup `url` + `contact_email` (field lain opsional) | `200 {listing_id,status:pending_review}` | `400 required` = **URL kiriman tidak memuat parameter wajib rute itu** (mereka memanggil 402 kita sendiri): susun URL dengan nama-nama dari `accepts[0].outputSchema.input.queryParams` + nilai contoh, jangan mengarang daftar field payload; `429 ip_rate_limit` muncul setelah ~6 kiriman → titrasi loop 20 menit |
| x402-list.com | **PER-ORIGIN** (lihat bagian di bawah) | `POST /api/v1/services/<slug>/request-update` | `serviceName`+`service_name`+`title`, `service_url`=ORIGIN, `url`=ORIGIN, `endpoints[]` (daftar path endpoint), `email`, `description`, `website_url`, `category` | `201 {request_id, status:pending_verification, ownership_token}` | kirim per-endpoint → **`409 This service is already listed`**; 1 pembaruan gratis / 30 hari, berikutnya **$0,25** (balasan menyebut `free_again_at`) |
| minia2a.uk | `POST /api/v1/publish-service` | `name`, `description`, `endpoint`, `price_cents` (integer), `category`, `wallet`, `signature` | 201 | **10 publish/wallet/24 jam** → `429 daily publish limit` |
| true402.dev | `POST /api/v1/services` | `url` = **ORIGIN** (bukan path endpoint) | `200` + manifest dibaca ulang | cukup sekali per origin |
| x402scan | `POST /api/trpc/public.resources.checkRegistered` | `url` | daftar registered | membaca manifest origin juga |
| x402apis.com | `POST` dari halaman `/submit` (Next.js server-action — lewat BROWSER, bukan curl) | `url` = rute lengkap (parameter apa pun; 402 terbit sebelum validasi), `email` | teks halaman: `Listed. We got a valid 402 with…` (sudah ada → `That endpoint is already listed`) | **±13 kiriman/jam** → di atas itu: "That's a lot of submissions. Try again in an hour"; listing GRATIS |
| api.x402dash.com | `POST /v1/register` | `url`, `name`, `description`, `price`, `payTo`, `network` | `200/201` lalu muncul di `GET /v1/labels`/`/v1/providers` | **5 kiriman/jam** → `{"error":"Rate limit exceeded: 5 per 1 hour"}`; host API = `api.` (host tanpa `api.` balas 404 halaman) |

### Titrasi, bukan borongan (pintu berbabras per-jam)

Pintu yang membatasi per JAM tidak bisa diisi loop per-endpoint biasa: kiriman ke-6..13 diterima, sisanya sia-sia, dan
borongan panjang justru menutup pintunya lebih lama. Bentuk yang terbukti: **daemon titrasi resumable** — berkas state
menyimpan slug yang SUDAH masuk, tiap putaran mengirim 3–6 produk, BERHENTI pada `429`, lalu tidur 15–30 menit dan
mengulang sampai semua produk tercatat. Jalankan di latar (satu proses, satu nama; verifikasi lewat `ps` sesudah launch),
tulis satu baris log per produk + status, dan baca-balik dari indeks pintunya (`/v1/providers?search=<nama>`) sebagai
bukti, bukan dari kode HTTP kiriman kita.

### Permukaan yang membuat katalog menemukan kita SENDIRI (tanpa submit)

Tiga katalog besar (x402apis, x402scan, agen indeks lain) menuliskan sumber penemuan mereka dan semuanya bisa dipenuhi:
Coinbase Bazaar, **`/openapi.json` di AKAR domain**, dan direktori lain. Jadi sebelum menghabiskan kuota kiriman:
(a) taruh spec itu di akar, tidak hanya di `/x402/openapi.json`; (b) sertakan `info.contact.email` — ini yang dipakai
untuk **verifikasi kepemilikan**; (c) siapkan `/favicon.ico` di akar API. x402scan cukup diberi SATU nilai (hostname,
form `/resources/register`) lalu ia memeriksa semua rute origin itu sendiri — perhatikan jumlah yang ia hitung
(pernah "51 endpoints" karena spec lama hanya 51 path, padahal katalog 91 → perbaiki spec dulu, baru daftar ulang).

## Pintu PER-ORIGIN: satu layanan, banyak endpoint (alur verifikasi kepemilikan)

Sebagian pintu tidak menyimpan satu entri per rute, melainkan **satu layanan per origin**. Mengirim rute ke-2..N
ke pintu seperti ini selalu ditolak duplikat (`409`), dan karena balasannya mirip galat validasi, mudah disalah-
baca sebagai "payload salah" lalu diulang-ulang tanpa hasil. Alur yang benar (terbukti tuntas):

1. Kirim SATU permintaan pembaruan berisi seluruh daftar endpoint (dibaca dari manifest kita), bukan satu per rute:
   `POST https://<pintu>/api/v1/services/<slug>/request-update` dengan `service_url` = **origin** kita dan
   `endpoints[]` = daftar path (`/x402/<slug>.php`).
2. Balasan `201` memuat `request_id`, `status: pending_verification`, dan **`ownership_token`** → statusnya baru
   "terkirim", belum terverifikasi. **Jangan kirim ulang permintaan** (permintaan ke-2 dalam 30 hari ditagih
   $0,25: balasannya `update_fee_required` + `accepts[]` + `free_again_at`).
3. Pasang token itu sebagai **satu baris berkas teks polos** di jalur yang diminta pintu — pada x402-list.com
   jalurnya `https://<origin>/.well-known/x402list.txt`. Verifikasi dulu isi HTTP-nya dari luar (`?cb=<epoch>`),
   baru lanjut; token biasanya kedaluwarsa 72 jam.
4. `POST .../api/v1/services/<slug>/verify-ownership {request_id, ownership_token}` → `{status: "verified"}`.
   Sesudahnya permintaan masuk **review manual** (notifikasi lewat email) — jadi "belum tampil" ≠ gagal.
5. Catat statusnya di berkas state pendaftaran sebagai **status layanan tunggal** (mis. `{"listcom": {"_layanan":
   "terverifikasi (menunggu review)"}}`) dan keluarkan pintu itu dari daftar pintu per-endpoint, supaya laporan
   tidak selamanya menampilkan `0/90` untuk layanan yang justru sudah terdaftar.

Konsekuensi praktis: kelas ini tidak bisa dicicil oleh loop per-endpoint; selesaikan satu kali, lalu jadwalkan
percobaan ulang pada tanggal `free_again_at` bila ingin memperbarui daftar endpointnya lagi.

## Katalog PENYEMAI (fasilitator) — pintu yang layak didahulukan

Katalog fasilitator lebih berharga daripada direktori biasa karena isinya **disapu katalog lain** dan
**diverifikasi dengan panggilan BERBAYAR**: satu pendaftaran menyebar ke beberapa penemuan sekaligus.

| Katalog | Panggilan | Field wajib | Balasan sukses | Pagar / perilaku |
|---|---|---|---|---|
| facilitator.ultravioletadao.xyz | `POST /discovery/register` | `url`, `type:"http"`, `description`, `accepts[]` (`scheme`,`network:"eip155:8453"`,`asset`,`amount`,`payTo`,`maxTimeoutSeconds`), `metadata{category,provider,tags}` | `201 {success:true}`; daftar ulang URL yang sama → `200 {updated:true, message:\"Payment terms updated…\"}` (mereka membandingkan dengan 402 hidup kita) | katalog hanya menampilkan entri yang **lolos probe 402 hidup**; baca statusnya `GET /discovery/resources?q=<host>` |
| api.dexter.cash (OpenDexter) | `POST /api/x402/resources/register` | **`resourceUrl`** (+ opsi `type`, `description`, `category`) | `200 {ok:true, resource:{id, resource_url, pay_to, accepts}}` | verifikator mereka memanggil **dan MEMBAYAR** tiap 24 jam, menilai mutu 0–100, skor ≥75 auto-lulus ke marketplace |
| facilitator.questflow.ai | `POST /discovery/register` | `url`, `type:"http"`, `description`, `accepts[]` | `200/201` per rute | terima borongan tanpa kuota ketat; pakai payload yang sama seperti UVD |
| api.cdp.coinbase.com (CDP Bazaar) | `POST /platform/v2/x402/discovery/register` | — | — | **401**: butuh akun/kunci CDP → catat sebagai langkah pemilik akun, jangan diakali. Registrasi saja TIDAK membuat entri muncul — lihat bagian "Indeks Agentic Market" |

### Indeks Agentic Market (Coinbase) dipicu oleh SETTLEMENT, bukan pendaftaran

Katalog dengan trafik agen terbesar (Coinbase Agentic Market / Bazaar, lalu x402.new, agentic.market, x402-bazaar.com
yang menempel padanya) mengindeks resource **setelah ada pelunasan pembayaran lewat fasilitator CDP**. Konsekuensi yang
mahal kalau salah paham: menambah rute, merapikan manifest, dan mendaftar ke 15 direktori tidak akan pernah memunculkan
entri di sana selama settlement kita dipegang fasilitator lain (payai/UVD). Dua aturan:

1. **Jangan mengklaim "sudah masuk Agentic Market" dari respons registrasi.** Bukti satu-satunya adalah entri yang
   tampil di katalog mereka untuk `payTo` kita (atau pembeli dari sana yang benar-benar membayar). Kalau belum ada
   settlement CDP, tulis apa adanya: *menunggu kunci CDP*.
2. **Kunci CDP = langkah pemilik akun, dan harus dicari dari DAFTAR kandidat, bukan satu path.** Kunci ditaruh 0600
   (`<dir-rahasia>/cdp-key.pem` + `cdp-name.txt` isi Key ID); pustaka gerbang membaca kandidat pertama yang ada
   (rahasia lokal → path hosting lama) lalu menandai `cdp_ready`; selama berkas belum ada, rantai fasilitator tetap
   jatuh ke payai sehingga penjualan tidak berhenti. Sediakan wizard ber-`getpass` agar Key ID + PEM tidak pernah
   melewati chat, dan sesudah kunci terpasang buktikan dengan satu panggilan BERBAYAR yang baris corongnya mencatat
   `facilitator: cdp` — bukan dengan `cdp_ready=true` saja.

Primitif tanda tangannya (JWT ES256, DER→raw) sudah dicatat di bagian sebelumnya; yang baru di sini adalah pemicu
indeksnya, supaya "kita sudah daftar di mana-mana" tidak disalahartikan sebagai "kita sudah terindeks di tempat
pembeli terbanyak".

### Pemetaan katalog fasilitator lain (diukur dengan menyapu dua pintu per kandidat)

Cara memetakan: untuk tiap kandidat uji `GET /discovery/resources?limit=1` (pintu BACA) lalu
`POST /discovery/register {"resourceUrl": <satu rute kita>}` (pintu TULIS). Hasilnya memisahkan tiga kelas yang
jangan dicampur:

| Kelas | Tanda | Contoh terukur | Tindakan |
|---|---|---|---|
| **Menerima** | POST → `200/201` (+ `id`) | UltravioletaDAO, Dexter, Questflow | daftarkan SELURUH rute |
| **Hanya dibaca (hasil crawl)** | GET katalog hidup, SETIAP jalur POST → **405** | Thirdweb (68 rb endpoint), Heurist, three.ws (4,5 rb), Celo, AlgoVoi, NEAR | JANGAN mengulang variasi nama jalur; masuk lewat feed fasilitator yang mereka rayapi |
| **Tertutup/mati** | `401` (butuh kunci) · `404` (tak ada rute) · `502` (server mati) · `400` (skema beda, tak dijelaskan) | CDP Bazaar · OpenFacilitator · 402104 · three.ws `/register` | catat apa adanya, jangan diakali |

Sumber daftar kandidat: `docs.x402.org/dev-tools/facilitators` (resmi) + direktori pengamat
`x402.watch` · `x402lens.com` · `x402gle.com` · `satohub.ai` · `ask402.ai` · `x402-trust.com`.
Batas 405 = metode itu memang tidak ada, jadi variasi `/api/...`, `/v1/...`, `/bazaar/...` hanya membuang waktu:
kedua-duanya membalas 405 yang sama → katalog itu **crawl-based**, bukan submit-based.

### Mengapa katalog penyemai didahulukan

- **UltravioletaDAO mengagregasi belasan fasilitator** (Coinbase CDP, PayAI, thirdweb, QuestFlow, …) dan
  memeringkat tier `first_party` > `vip` > `verified` (lolos probe 402 hidup) > `listed`.
- **Dexter merayapi PayAI + CDP + Ultravioleta tiap 2 jam**, lalu verifikatornya membayar tiap rute tiap 24 jam;
  marketplace-nya dibaca agen lewat MCP (`x402_search` di klien ChatGPT/Claude/Cursor).
  Konsekuensi: mendaftar di SATU katalog besar = memberi makan crawler katalog lain, tanpa mendaftar ulang.
- Karena itu urutan kerja yang benar: **daftar ke katalog penyemai dulu** (UVD + Dexter + Questflow), baru sebar ke
  direktori biasa; direktori biasa sering hanya membaca manifest kita dan tak memberi pembeli tambahan.

### Membaca kedudukan kita sendiri (gratis)

- `GET https://settled.tools/discovery/resources?q=<host>&limit=100` → per rute:
  `metadata.settled{status, payability, delivery_verified, quality, last_probe_at}` + harga & contoh jawaban yang
  mereka lihat. Satu panggilan untuk memutuskan apa yang diperbaiki. Feed-nya **cache ~10 menit** dan probe mereka
  lebih lambat daripada deploy kita, jadi bandingkan `last_probe_at` sebelum menyimpulkan tambalan gagal.
- `GET https://facilitator.ultravioletadao.xyz/discovery/resources?q=<host>&limit=100` → per rute: `curation.tier`,
  `health{status,httpStatus,latencyMs,probeMethod,verifiedBy}`, `priceFreshness`. `verifiedAlive` di `/discovery/stats`
  memperlihatkan komposisi katalog mereka. Pencarian `q=<host>` di sini bisa menampilkan SATU rute dulu walau 46 baru
  didaftarkan — itu antrean probe mereka, bukan kegagalan pendaftaran.
- `GET https://x402.dexter.cash/discovery/resources?q=<host>&limit=100` → katalog Dexter. Halaman katalog mereka
  besar (ribuan entri) dan pengecekan `q=` bisa hanya menyentuh halaman pertama: "kita=0" dari satu halaman BUKAN
  bukti belum masuk.

## Skrip pendaftar = artefak juga: host kanonik dan manifest bersih

- Sebelum menjalankan batch, `grep -n 'sslip\|host-lama' daftar69.py sebar_bazaar.py` harus kosong. Konstanta
  `BASE`/`ORIGIN`/`MANIFEST` di skrip masih menunjuk host lama → `301` mengubah POST menjadi GET (body hilang),
  kiriman gagal senyap walaupun endpoint sehat. Ganti ke host kanonik lalu baca manifest live dengan cache-buster.
- Manifest `/.well-known/x402.json` hanya boleh memuat rute `.php` berbayar. Entri non-produk (`coba?tool=gas`,
  `delta.json`, `_probe_env.php`) ikut tersapu semua pintu lalu tercatat gagal — hasilnya pintu yang sebenarnya
  lengkap tampak `114/116` selamanya. Buang entri itu dari manifest sebelum menilai kelengkapan.
- `daftar69.py` membaca meta katalog dengan kunci `category/params/description` (bukan `kat/param/desc`); kalau
  kuncinya salah, daftar pintu tidak menyimpan contoh parameter dan validasi contoh di pintu bisa menolak.
- Setelah batch 17 produk baru: 10 pintu langsung 17/17; `scriptmaster` sebagian lalu `429`; `the402`, `x402dash`,
  `agenttools`, `payapi` bisa `0/17` karena `429` pertama — itu belum terkirim, bukan gagal. Bazaar (indeks lewat
  settlement) diisi dengan `sebar_bazaar.py --kirim`: 17 pembayaran self-pay → 129/129 slug terindeks.

## Aturan yang menghemat waktu

1. **Kuota ≠ gagal.** `429 submit_quota` (settled) dan `429 daily publish limit` (minia2a) hanya berarti kuota harian;
   listing lama tidak terpengaruh. Jadwalkan percobaan ulang — penunggu yang sudah dipakai sekarang: tiap **5 JAM**
   (preferensi operator; 10 menit = menabrak kuota yang sama), periksa cooldown per pintu, coba hanya pintu yang
   sudah lewat cooldown, tidur 5 jam, kabari Telegram saat semua produk baru penuh, sediakan saklar STOP. Jangan
   menyimpulkan pintu itu mati atau membuang resource-nya.
2. **Perbaiki payload dari pesan validasi, jangan menebak.** Pesan `invalid_input`/`required` dari pintu menyebut field
   persis yang hilang (`resource`, `contact_email`, `service_url`, `resourceUrl`) — satu percobaan cukup untuk membetulkan.
   Validator berbasis zod bisa memberi pesan menyesatkan lebih dulu (`Expected object, received array`) sebelum menyebut
   field yang benar-benar hilang; iterasi mengikuti NAMA FIELD di pesan terakhir, bukan bentuk yang kita kira.
3. **Cari rute submit di dokumen agen provider SEBELUM menebak hostname.** Bacaan `/llms.txt`, `/skill.md`, `/browse`,
   atau README paket npm mereka memuat jalur + field resmi (contoh: rute Dexter & daftar produk berbayar settled.tools
   hanya muncul di dokumen/README, bukan di beranda). Menebak 7 hostname memberi 404 semua.
4. **Registrasi ≠ tampil.** Katalog penyemai hanya menampilkan entri yang **lolos probe 402 hidup**; setelah `201` untuk
   N rute, yang terlihat bisa 1 dulu. Ukur jumlah tampil tiap hari (pemantau), jangan menyimpulkan tambalan gagal
   atau pendaftaran hilang.
5. **Pintu yang membaca manifest origin tidak perlu submit per endpoint.** Setelah `/.well-known/x402.json` memuat
   resource baru, posting ulang `{url: <origin>}` ke true402/x402scan sudah menyegarkan seluruh daftar; jangan
   mengulang satu submit per endpoint di sana.
6. **Status pintu berbentuk state, bukan boolean.** `verified:true`, `x402Verified:true`, `verified` (tier), dan
   `pending review` adalah keadaan berbeda. Catat keadaannya apa adanya; jangan lapor "terdaftar" dari `200` tanpa id/status.
7. **Verifikasi sesudah daftar:** `curl` endpoint-nya harus `402` + `accepts[]` dua entri (v1 `base`, v2 `eip155:8453`),
   dan untuk server MCP buktikan `POST {"method":"tools/list"}` memuat tool baru sebelum menyebut sudah terpasang.
8. **Jalankan pendaftaran borongan sebagai skrip ber-loop, bukan ketikan tangan.** Satu skrip `daftar_<pintu>.py`
   membaca manifest, mengirim tiap rute dengan jeda 2 dtk, BERHENTI pada `429` (bukan mengulang), dan mencetak
   ringkasan `terdaftar/gagal`; jalankan sebagai proses latar saat borongan, lalu simpan lognya sebagai bukti.
9. **Hitung kemajuan loop dari berkas STATE, bukan dari berkas ringkasan terpisah.** Ringkasan yang ditulis oleh
   sebagian putaran bisa basi (terukur: ringkasan bilang `terdaftar 592` sementara state sebenarnya 818), dan loop
   yang berhenti pada cabang "tanpa kemajuan" akan MATI DINI karena membacanya. Baca status per (produk × pintu)
   dari satu sumber yang ditulis tiap putaran, dan tetapkan berhenti hanya bila beberapa putaran berturut-turut
   tidak ada status baru.
10. **Sebelum loop panjang, uji satu rute ke setiap pintu dan catat kelasnya** (per-endpoint / per-origin /
    rate-limited / tertutup). Borongan ke pintu per-origin = kiriman terbuang, dan ke pintu yang menghitung kuota
    per-periode = antrean panjang tanpa manfaat.

## Pintu yang MEMBAYAR probe kita (paling layak dikejar lebih dulu)

Sebagian katalog membuktikan mutu endpoint dengan **membeli satu panggilan** ke kita. Itu uang nyata + badge,
dan hanya butuh dua field yang sering terlewat:

- `market402.com/submit`: `paid_probe_optin:true` + `max_probe_usd` (default mereka 0,05) + `declared_price_usd`.
  Baca-balik `GET /optin.json` → cari `resource` kita + `max_probe_usd`; `GET /verified.json` → badge + `score`.
  Indeks mereka **dibangun ulang berkala** (`generated` ada di berkasnya): entri baru muncul di putaran berikutnya,
  dan flag `has_sample_input` menyusul — karena itu pemantau berkala (bukan pembacaan sekali) yang jadi bukti.
- **`sample_input` menentukan probe berbayar berhasil atau tidak**: kirimkan peta nama→nilai untuk SELURUH parameter
  yang rute itu iklankan (nilai nyata, bukan kata `example`). Sumber nilai: katalog sendiri (params + contoh), plus
  peta kecil nama→nilai untuk argumen umum (`chain: base`, `address: 0x…USDC`, `ip: 8.8.8.8`, `q: ethereum`,
  `inst: BTC-USDT-SWAP`, `expr: 0 5 * * *`). Entri tanpa `sample_input` tetap boleh kirim ulang (upsert).
- Kirim sebagai skrip resumable (satu baris log per produk, jeda ~1 dtk, state menandai slug yang sudah masuk),
  lalu jalankan sekali lagi dengan `sample_input` — dua gelombang itu idempoten.

## Menambang kandidat pintu dari indeks besar (dan batas nyatanya)

Indeks pengamat yang sudah menyapu ratusan ribu resource memuat daftar domain yang belum kita kenal. Cara yang
terbukti: `GET https://market402.com/operators.json` (ribuan operator + `endpoints`, `score_median`, `grade`) →
saring nama yang berbau katalog (`list|dir|catalog|market|bazaar|index|hub|discover|store`) → uji tiap kandidat
untuk pintu tulisnya.

Hasil terukurnya penting supaya tidak mengulang kerja: dari 18 kandidat "direktori" hasil tambang, **nol** menerima
pendaftaran lewat API generik (`/submit`, `/api/submit`, `/api/register`, `/register`, `/api/v1/submit`, …):
balasan `404`, `405`, atau `200` berisi kerangka SPA. Dua aturan turunannya:

1. **`200` + HTML = pintu palsu, bukan pintu hidup.** Uji satu jalur ACAK di host yang sama; bila status/nama berkas
   sama, host itu SPA yang membalas `200` untuk semua jalur. Pendaftaran nyata selalu berbentuk JSON berisi id/status
   atau `400/422` yang menyebut field yang kurang.
2. **Jangan menebak lagi setelah dua kelas terbukti**: di ekosistem x402 pintu tulis yang benar-benar ada berbentuk
   (a) formulir web/Next.js server-action (x402apis, payapi, x402scan), (b) direktori khusus dengan API sendiri
   (`market402.com/submit`, `api.x402dash.com/v1/register`), (c) katalog penyemai fasilitator (UVD/Dexter/Questflow),
   dan (d) penemuan otomatis dari `/openapi.json` akar + `.well-known/x402.json`. Menyapu jalur generik ke domain acak
   hanya membuang waktu — perluas (d) dan titrasi (a)/(b) sebagai gantinya.

Kelas terkait yang tidak bisa lewat verifikasi kepemilikan otomatis: direktori dengan pintu **ber-JWT** (mis. CDP)
balas `401` sampai pemilik akunnya membuat kunci. Primitif tanda tangannya (bila kuncinya sudah ada) adalah
**JWT ES256**: header `{alg:ES256, kid:<keyId>, typ:JWT, nonce}` + body `{sub:keyId, iss, aud:[service], nbf, exp,
uri:"<METHOD> <host><path>"}`; PHP bisa menandatangani dengan `openssl_sign(OPENSSL_ALGO_SHA256)` lalu **konversi DER
→ raw 64 byte** (r‖s, masing-masing dipad 32 byte) — tanpa itu tanda tangannya ditolak walau `openssl_sign` sukses.
Primitif ini sudah diverifikasi ulang terhadap kunci publik; integrasi fasilitatornya tetap harus dipasang sebagai
**rung pertama yang gagal-lalu-jatuh** ke rantai fasilitator lama, supaya kunci yang belum ada tidak mematikan penjualan.

## Toolkit MCP = kanal penemuan paling murah

Riset pasar menunjukkan agen membeli dari **toolkit yang sudah ada di tangan mereka**, bukan dari rute termurah yang
baru ditemukan. Karena itu setiap resource baru harus masuk ke server MCP kita sebagai tool:

1. Tambah entri service (nama tool, `price_usd`, builder URL dari argumen) + skema `inputSchema` dengan `description`
   yang menyebut kegunaannya dalam satu kalimat ("Real-time X across N chains, so an agent can …").
2. Naikkan versi server setelah menambah tool, unggah, lalu buktikan jumlah tool lewat `tools/list` (bukan dari berkas lokal).
3. Sertakan tool itu di katalog yang dijawab server (`x402_catalog`) supaya agen yang sudah memakai satu tool menemukan sisanya.

## Kandidat pintu hasil dork (diukur; kelasnya jelas, jadi tidak perlu ditebak ulang)

Dork yang membuahkan kandidat (jalankan ke mesin pencari, bukan GitHub code search): `x402 facilitator list discovery
resources`, `x402 bazaar directory submit resource free listing`, `new x402 marketplace agents buy APIs directory`.
Kelas tiap kandidat sesudah diukur — jangan mengulang variasi jalur POST pada yang sudah masuk kelas "form JS" atau
"berbayar":

| Host | Hasil ukur | Kelas | Tindakan |
|---|---|---|---|
| `x402.new` | `GET /api/services` → 200, 24 item (`slug,name,provider,host,resource,category,priceUsd,networks,calls30d,payers30d,curated`); `POST /api/services` → **405**; `/submit` = halaman | direktori terkurasi, submit lewat UI/JS | butuh browser; jangan kirim POST ke `/api/services` |
| `bazaar.agentexchange.work/listings` | **402** — listing $1 per 30 hari | berbayar | lewati kecuali mau bayar |
| `bazaar.saylorinnovations.com/publish` | 200; POST `/publish`, `/api/publish`, `/api/submit`, `/api/resources` semua **405**; form digerakkan `assets/bazaar.js` (memanggil `/api/resources/<probe>`) | form JS, validasi manifest | kirim via browser; POST langsung selalu 405 |
| `aiagentstore.ai/services-for-ai-agents/tag/x402` | 200, direktori | belum diuji submit-nya | periksa form sebelum kirim |
| `hub.agent-tools.cloud` | `/` dan `/backends` → **503** | mati (BEDA dari `agent-tools.cloud` yang punya API kunci) | jangan dicampur dengan agent-tools.cloud |
| `402md/facilitator` (GitHub `docs/reference/api/discovery.md`), Fireblocks `developers.fireblocks.com/docs/x402-facilitator-product-catalog`, `docs.x402layer.cc/agentic-access/marketplace` | dokumentasi | kandidat FASILITATOR/katalog, bukan direktori submit | baca dokumennya dulu; ini kelas yang memberi indeks turunan |

Catatan `x402-list.com`: selain kuota per layanan, kiriman per-endpoint dibalas `429 "Please wait 7 days between
submissions"` (per EMAIL), dan payload tanpa `description` dibalas `400 Description is required`. Artinya plafon pintu
ini sudah tercapai begitu satu layanan terverifikasi — jangan mengisi loop untuk mengejar `180/180` di sini; anggap
pintu selesai dan pindah ke kandidat lain.
