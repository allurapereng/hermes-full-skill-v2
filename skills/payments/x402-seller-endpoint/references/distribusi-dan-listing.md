# Distribusi: di mana endpoint berbayar & MCP harus muncul

Menjual = 10% membangun, 90% ditemukan. Band harga di pasar ini rata ($0,002–$0,0085), jadi pembeda
satu-satunya adalah **jumlah pembeli**. Daftar di bawah adalah kanal yang benar-benar bisa dipakai agen
(tanpa akun berbayar, tanpa GitHub token, tanpa kartu kredit) — semua sudah diuji.

## Prasyarat yang membuat 7 direktori langsung menerima

Direktori modern menolak dengan alasan yang samar (`Missing input schema`). Yang mereka butuh, semua di AKAR domain
(bukan di dalam folder endpoint):

| berkas | isi minimal |
|---|---|
| `/.well-known/x402.json` | `{version, resources:[{url, description, accepts:[v1+v2]}]}` — satu entri per endpoint berbayar |
| `/openapi.json` | OpenAPI 3.1, tiap operasi berbayar diberi `x-payment-info` + parameter schema |
| `/.well-known/x402-service.json` | manifest layanan (dibaca true402) |
| `/.well-known/mcp.json` | kartu server MCP (dibaca mcpub.dev) |
| `/llms.txt` + `/server.json` | ringkasan manusia/mesin + manifest registry |

Selain itu challenge unpaid harus **x402 versi 2** (bukan hanya v1): `x402Version:2`, `accepts[]`
(`scheme,network:eip155:8453,amount,asset,payTo,maxTimeoutSeconds`), `resource{url,description,mimeType}`,
`extensions.bazaar.info{input(schema+queryParams),output}`, plus header `PAYMENT-REQUIRED` berisi JSON yang sama.
**Jangan kirim `WWW-Authenticate`** — di sebagian hosting itu mengubah status 402 jadi 401.

## Kanal yang BERHASIL (read-back sudah diverifikasi)

**1. Official MCP Registry (registry.modelcontextprotocol.io) — jalur paling kuat.**
Crawler besar (Glama, fewservers, agentsindex, github.com/mcp) menarik dari sini tiap hari/jam, jadi satu publish
menyebar ke banyak direktori.

```bash
# 1. unduh binari resmi
curl -sSL <release-url>/mcp-publisher -o bin/mcp-publisher && chmod +x bin/mcp-publisher
# 2. verifikasi domain (bukan HTTP, bukan OAuth)
./bin/mcp-publisher login dns --domain=<domain-kita>
#    → cetak TXT record; tambahkan di DNS apex, mis.:
#      v=MCPv1; k=ed25519; p=<kunci-publik-dari-perintah>
# 3. publish manifest server.json (name WAJIB diawali domain terbalik: id.my.<domain>/<nama>)
./bin/mcp-publisher publish server.json
# 4. bukti
curl -s 'https://registry.modelcontextprotocol.io/v0/servers?search=<nama>' | jq '.servers[0].server.name'
```

Login HTTP (`login http`) balas 404 — pakai jalur DNS. Isi `server.json` minimal:
`name`, `description`, `version`, `websiteUrl`, `remotes[] = [{type: streamable-http, url: https://<host>/x402/mcp.php}]`.

**2. settled.tools** — `POST /v1/submit {url}` → 202, lalu `POST /v1/claim` (tanda tangan EIP-191 atas
`message_to_sign` PERSIS). Setelah terklaim, scout-nya membeli endpoint kita sungguhan (uang nyata +
`delivery_receipt` publik). Ini kanal yang paling cepat menghasilkan pembelinya. Dua hal yang menghemat waktu
besar: (a) indeksnya **disemai otomatis** dari katalog publik empat fasilitator — CDP Bazaar, PayAI, Dexter,
UltravioletaDAO — plus katalog PayAPI Market, maksimum 500 endpoint per host, jadi cukup berada di SALAH SATU
katalog itu untuk ikut terindeks (tidak perlu daftar ke mereka lebih dulu); (b) scout mereka membeli ~sepekan
sekali **per endpoint** pada HARGA KITA (batas $1,00 adalah plafon mereka, bukan bayaran kita) — jadi setiap rute
yang benar-benar berfungsi menambah peluang pembelian luar, dan rute mati justru merusak catatan.
(c) **Semaian itu bisa DIPERCEPAT — daftar langsung ke katalog penyemainya, jangan menunggu crawl mereka:**
`POST https://facilitator.ultravioletadao.xyz/discovery/register` (satu POST per rute; katalog menampilkan
entri hanya setelah probe 402 hidup mereka, tier `verified`) dan `POST https://api.dexter.cash/api/x402/resources/register`
(field wajib **`resourceUrl`**; verifikator mereka lalu MEMBAYAR tiap rute tiap 24 jam dan skor ≥75 auto-lulus).
Bentuk payload tiap pintu: `registrasi-pintu-dan-kuota.md`.

**3. minia2a.uk** — `register-simple` + `publish-service` (fee 0%). Butuh tanda tangan teks
`minia2a publish: <wallet>`; `price_cents` **integer** minimum 1 sen, `description` ≤480 byte.
Batas platform: **10 layanan baru per wallet per 24 jam** → lewat batas = HTTP 429 + `retryAfter` (bukan error);
jadwalkan ulang, jangan ulangi berturut-turut.

**4. Direktori x402 yang menerima tanpa akun** (semua satu POST, balasan 2xx = terdaftar):

| kanal | cara daftar |
|---|---|
| x402dash | `POST https://api.x402dash.com/v1/register {"url":…}` → 201; cek `GET /v1/liveness?endpoint=…` |
| scriptmasterlabs | form `POST https://scriptmasterlabs.com/x402-directory/submit` (field `url`); cek feed `/x402-directory.json` |
| Sarnai board | `POST https://board.sarnai.dev/listings {name,description,endpoint_url,payment_options[]}` → 201 |
| the402 | form `POST https://the402.dev/submit` (field `resource`) |
| agent402 | `POST https://agent402.tools/api/index/register {"origin"}` → `{listed:true}` |
| true402 | `POST https://true402.dev/api/v1/services {"url"}` (membaca `/.well-known/x402-service.json`) |
| x402scan | `POST https://www.x402scan.com/api/trpc/public.resources.registerFromOrigin?batch=1 {"0":{"json":{"origin"}}}` |
| mcpub.dev | `POST https://mcpub.dev/mcp` tools/call `submit` (wajib `/.well-known/mcp.json`) |
| agent-tools.cloud | `POST /api/v1/submit` (x402) + `POST /api/v1/mcp/submit` (MCP) |
| youraitools.co | `POST https://api.youraitools.co/listing/v1/submit` (manifest `x402` dan `mcp`) |

**5. Formulir direktori MCP/gratis** (tanpa akun, tanpa GitHub):
- `mcpservers.org/submit` → "Submission Successful!" + screenshot (review ≤2 minggu)
- `agenticskills.io/submit?type=mcp` → deskripsi ≤200 char (di atas itu ditolak validasi)
- `agentsindex.org/submit` (plan Free) — form ter-reset tanpa banner; anggap sukses lalu verifikasi di registry
- `serverdex.io` — **syarat 1 backlink**: pasang tautannya di footer halaman kita dulu, baru submit
- `fewservers.com/mcp/submit` — form ringkas lalu minta dikirim via email ke alamat mereka

**6. Menunggu review manusia (bukan gagal)** — cek ulang berkala, jangan kirim berulang: `402index.io`,
`x402-list.com`, `payapi.market`, `x402-trust.com`, `connskill` (aktivasi listing minta 3 USDC — JANGAN dibayar),
`mcpub.dev`, `agent-tools.cloud`, `youraitools.co`.

## Kanal yang GAGAL (jangan ulang)

| kanal | sebab |
|---|---|
| Smithery (smithery.ai) | proxy/managed identity mereka dimatikan; tidak ada form submit server baru |
| PulseMCP | `Access Denied` untuk IP datacenter; submisi manual juga dihentikan |
| mcp.so | hanya bayar — tidak ada antrean gratis |
| mcp.directory, GitHub awesome-list | butuh GitHub Repository URL / PR dengan token |
| Coinbase CDP Bazaar | jalurnya ADA tapi tertutup: `POST api.cdp.coinbase.com/platform/v2/x402/discovery/register` balas **401** (butuh akun/kunci CDP) → catat sebagai langkah pemilik akun, jangan diakali. Tetap tidak wajib: katalognya justru SUMBER SEMAIAN bagi indeks pihak lain (settled.tools membacanya), jadi berada di katalog fasilitator lain sudah cukup untuk ditemukan |
| mcpmarket.com | 429 + "Vercel Security Checkpoint" dari IP datacenter |
| thecleansite.com | butuh akun + coupon 90 hari + ≥3 profil sosial |
| nohumans.directory, ontarioprotocol, 402post | direktori BERBAYAR (kita yang membayar) — jangan dicampur dengan kanal yang membayar kita |

## Katalog sisi-pembeli: kuota per ALAMAT, daftar harga, dan disiplin belanja

Katalog besar tidak hanya mendaftar — ia MENILAI dan MEMBELI. Karena itu perlakukan mereka sebagai pihak
yang menguji kita, bukan sebagai layanan yang kita beli.

- **Dokumen resmi mereka bisa ditarik sebagai teks** dan lebih murah daripada menebak: `GET /llms.txt`
  (puluhan KB, memuat cara bayar, produk, kuota, dan mekanik penilaian). Setiap balasan galat yang menyebut
  rute dokumentasi (`docs: https://…/llms.txt`) adalah petunjuk gratis — buka, jangan tebak.
- **Harga produk mereka terbaca mesin**: `GET /v1/terms`. Daftar terukur (Des 2026): Check $0,002 · Endpoint
  search $0,005 · Preflight $0,005 · Payer record $0,10 · Day pass $0,05 · 30-day pass $1 · Yearly $10 ·
  Seller Watch $5 · Proven $5 · **Seller re-test $2** · Watchdog $2 · Index export $5.
- **Jangan membeli paket untuk memancing pembelian.** Re-test $2 dan Proven $5 mendatangkan pembelian pada HARGA
  KITA ($0,001–0,003) ⇒ rugi terukur, dan bila saldo dompet < harga paket pilihannya memang tidak ada. Yang
  gratis sudah cukup: nilai-pemanggilan gratis, re-test mingguan gratis, dan catatan penjual publik.
- **Papan bukti pembeli luar**: `GET /v1/seller-record?wallet=<payTo>` memuat `status`, `plan`, dan
  `purchases{total,delivered,failed,unverified,refused,endpoints_bought,last_at,on_request}` serta ringkasan
  `endpoints{live,payable_now}`. Baca `delivered` + `last_at` sebagai bukti pembeli pihak luar — bukan dari
  hitungan internal kita.
- **Kuota gratis dihitung per ALAMAT, bukan per kita.** Badan balasan `429` memuat `used_today`, `free_per_day`,
  `counted_by: address`, `shared_by_clients{clients,note}`, `resets`, dan `how_to_continue` — bacanya, jangan
  simpulkan pintunya rusak. Di VPS bersama, klien lain ikut memakai alamat yang sama: terukur `used_today 326`
  dari `250/hari` (10 klien × 25) sehingga pemeriksa gratis habis sebelum kita memakainya. Tindakan benar:
  tunggu reset (00:00 UTC) lalu nilai ulang otomatis, atau naikkan kuota dengan `payer record` ($0,10) yang
  mensyaratkan wallet sudah membayar seller x402 pada **≥3 hari berbeda dalam 30 hari terakhir**.
- **Nilai diri lewat pemeriksa milik katalog, bukan lewat keyakinan sendiri**: `GET /v1/free/check?url=<endpoint>`
  mengembalikan `delivery_verified`/flag/latensi versi mereka. Pola pemantau yang dipakai: tunggu sesudah reset
  kuota, periksa contoh rute termurah, simpan hasilnya ke JSONL, lalu kirim ringkas ke operator — dan ulangi tiap
  hari (contoh hidup: `pantau_settled.py` di workspace penjual).
- **Lebih murah: buka feed discovery mereka untuk SELURUH portofolio dalam SATU panggilan** —
  `GET /discovery/resources?q=<host-kita>&limit=100` (gratis, cache ~10 menit, tanpa kuota per-endpoint) memuat
  item kita dengan `metadata.settled{status, payability, delivery_verified, quality, price_usd, last_probe_at}`.
  Ini pandangan pihak pembeli atas semua rute sekaligus — pakai untuk memutuskan apa yang diperbaiki, dan simpan
  kuota `/v1/free/check` (yang per-endpoint) untuk memeriksa ulang rute yang sudah diperbaiki.
- **Kosa kata status yang harus dibedakan**: `status` live/degraded/dead · `payability` `payable` (harga & penerima
  terbaca) vs `delivered` (mereka BENAR-BENAR sudah membeli dari rute itu) · `delivery_verified` = jawaban kita sudah
  dibandingkan dengan contoh yang kita terbitkan · `quality` = skor komposit mereka.
- **Perubahan kita TIDAK langsung terlihat di sana** — feed-nya cache ~10 menit dan siklus probe mereka lebih lambat
  lagi (harga & contoh yang mereka tampilkan bisa berjam-jam tertinggal dari rute hidup). Jangan menyimpulkan
  "tambalan gagal" dari satu pembacaan segera sesudah deploy: bandingkan `last_probe_at` dengan waktu deploy, lalu
  jadwalkan pemeriksaan ulang otomatis (~25 menit) dan laporkan sebelum/sesudah lewat pesan, bukan dengan menunggu.

## Berpikir pasar, bukan fitur

- Band harga: `GET https://settled.tools/v1/free/endpoints?status=live&sort=quality` · skala pemenang:
  `GET /v1/free/earners` (ribuan dompet pembeli, puluhan ribu USD).
- **Klas yang sudah laku di daftar itu wajib jadi kandidat pertama** sebelum mengarang resource baru
  (mis. harga+likuiditas token on-chain, agenda pasar prediksi, pencarian web, konversi markdown).
- **Cari kategori yang SEMPIT pasokannya, bukan yang ramai.** Hitung per kategori: jumlah endpoint, harga median,
  dan pembeli per endpoint. Kelas dengan penjual dominan (mis. verdict token: satu penjual $45k / 5.944 pembeli)
  hanya bisa disaingi lewat harga dan mutu; kelas langka (mis. router/kesehatan RPC: ratusan endpoint, tanpa penjual
  dominan) memberi ruang masuk lebih besar.
- **Berhenti membeli dari endpoint pihak lain.** Uji-beli untuk "membuktikan" produk orang lain adalah
  BIAYA, bukan pendapatan: satu sesi bisa menghabiskan lebih banyak daripada yang masuk. Untuk menguji
  alur bayar sendiri, cukup bayar ke endpoint MILIK SENDIRI (uang kembali ke wallet yang sama, yang hilang
  hanya fee fasilitator/gas) atau pakai `dry_run` yang mengembalikan challenge 402 tanpa settle.
- Umpan yang terbukti menarik perhatian: **delta indeks** (endpoint baru/mati/berubah harga 24 jam) lebih
  dicari daripada daftar statis — kita menghitungnya dari inventori (mis. Bazaar) + log bergulir.

## Bungkus jadi MCP agar ditemukan agen

Satu server MCP (stdio + streamable HTTP) yang membungkus semua endpoint berbayar lebih mudah ditemukan
daripada N URL lepas:

- STDIO: `@modelcontextprotocol/sdk` + `ethers`; tanpa kunci pembayar, tool berbayar mengembalikan
  challenge 402 (informasi payTo/harga gratis) — pembeli tetap melihat harganya.
- STREAMABLE HTTP: satu berkas PHP di hosting yang meneruskan GET nyata ke endpoint kita dan mengembalikan
  402 apa adanya; penandatanganan EIP-3009 dilakukan pemanggil (hosting tidak menyimpan private key).
- Sertakan satu tool GRATIS (katalog) supaya agen bisa menemukan harga tanpa uang.
