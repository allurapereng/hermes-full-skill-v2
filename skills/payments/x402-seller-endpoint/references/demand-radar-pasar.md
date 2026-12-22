# Agent Demand Radar — intelijen permintaan pasar x402 (2026-12-15)

## Kenapa ini dibuat
Rute kita (on-chain/RPC, DNS) berada di kelas paling JENUH: 49–52 panggilan per penjual per 30 hari.
Kelas terpadat justru vision (1.040/penjual) dan verdict keamanan (443–799/penjual, median $0,015–0,02).
Menambah rute di kelas jenuh = bersaing dengan 3.600–8.800 penjual untuk remah.

## Sumber data yang tidak dimiliki pesaing
Katalog Bazaar (`api.cdp.coinbase.com/.../discovery/resources`, cermin 179 MB = `_bazaar.json`)
memuat per endpoint field `quality`:
- `l30DaysTotalCalls` — panggilan 30 hari
- `l30DaysUniquePayers` — pembeli unik 30 hari
- `lastCalledAt`
Korpus 51.155 endpoint = 5.011.478 panggilan/30 hari. Ini data permintaan NYATA, bukan tebakan.

## Angka pasar terukur (30 hari)
| niche | panggilan | penjual | panggilan/penjual | median $ |
|---|---|---|---|---|
| image/vision | 2.483.587 | 2.387 | 1.040 | 0,01 |
| security/verdict | 2.475.213 | 5.586 | 443–799 | 0,015–0,02 |
| token price | 2.716.498 | 8.784 | 309 | 0,01 |
| health | 186.276 | 751 | 248–337 | 0,008 |
| time/utility | 895.629 | 7.511 | 119–171 | 0,005 |
| onchain/rpc | 187.162 | 3.616 | 52 | 0,0068 |
| dns/network | 192.680 | 3.971 | 49 | 0,01 |

Pelajaran harga: yang ber-volume besar menjual **utilitas sepele $0,005** (waktu server, UUID, ping:
±153.000 panggilan masing-masing oleh satu penjual) dan **verdict $0,02** (juara 1,83 juta panggilan).
Pasar membayar $0,02 untuk verdict — dua kali lipat harga kita sebelumnya.

## Produk: /x402/demand.php (0,003 USDC)
Dua mode:
- `need=<kata kunci>` → daftar pendek endpoint hidup yang cocok, diperingkat permintaan terbukti
  (calls/payers 30 hari) + harga + `template` siap-panggil + `niche_context`.
- tanpa `need` → peta celah 18 niche (calls/penjual + median harga).
Penggaet gratis: `/x402/demand-niches.json` (482 KB, 18 niche) supaya crawler menemukan lalu naik ke berbayar.

## ATURAN PERINGKAT (jebakan yang sudah kena)
Jangan urutkan murni `skor_kata_kunci` desc: endpoint 61 panggilan menumpuk di atas juara
1,83 juta panggilan hanya karena lebih banyak kata cocok. Benar: `skor * log10(1+calls)`,
tie-break `calls` desc. Permintaan yang menentukan, relevansi jadi pengali.

## Jebakan teknis
- `amount` di Bazaar bisa berupa string desimal (`"0.01"`) ATAU integer atom (`"50000"`). Parser
  yang memaksa `int()` langsung meledak `ValueError: invalid literal for int() base 10: '0.01'`.
  Anggap dolar bila memuat titik, bagi 1e6 bila bilangan bulat besar.
- Indeks penuh 51k = 15,4 MB mentah (terlalu berat untuk hosting bersama). Iris ke `calls>=20` =
  1.877 endpoint = 0,41 MB; tabel niche dihitung dari SELURUH korpus supaya angkanya tetap pasar.
- Alat unggah `mcp_full.py tulis` hanya teks (biner → UnicodeDecodeError) → simpan indeks sebagai
  JSON polos, bukan .gz; endpoint PHP dibuat mencoba `.gz` lalu `.json`.

## Cara memakai ulang
Muat ulang korpus (`_bazaar.json`) → hitung ulang irisan + tabel niche → unggah
`demand-index.json` → endpoint menyajikan. Skrip: `x402-new/daftar_demand.py`.
Bukti bayar nyata: tx `0xf44cbd7f46edaa513ad444205abfc4d65f0b348cba2cafa6c2af35ab99ee7795`.

## SEBARAN PRODUK (8 kategori baru, 2026-12-15)
Aturan: JANGAN menambah rute di kelas jenuh (on-chain/RPC 52 panggilan/penjual, DNS 49).
Tambahkan di kelas padat dan tanpa biaya API. Yang dipasang:

| endpoint | kategori | harga | sumber |
|---|---|---|---|
| verdict | security/verdict | 0,015 | GoPlus token_security (kelas median $0,015–0,02) |
| health | health | 0,004 | NCBI E-utilities esearch+esummary |
| timekit | time/utility | 0,003 | murni lokal (now/convert/add/between/week/cron) |
| weather | weather | 0,003 | Open-Meteo forecast + geocoding |
| fx | market/economy | 0,003 | frankfurter (ECB) + Coinbase spot |
| wiki | knowledge | 0,003 | Wikipedia query + REST summary |
| sanctions | legal/compliance | 0,005 | indeks OFAC SDN (23.949 nama + 4.306 alias) |
| imagestats | image/vision | 0,004 | GD lokal (pHash aHash 8x8, warna dominan) |

Katalog akhir: 36 resource (34 berbayar, 2 gratis).

## Cara membangun produk baru TANPA menebak
1. **Ukur dulu server hosting** dengan berkas pemeriksa sementara (`_probe_env.php`) yang melaporkan
   ekstensi PHP + menjangkau host kandidat. Terbukti: PHP 8.3, curl/gd/gmp/intl ada, memori 128 MB, dan
   9/9 host target terjangkau. **HAPUS/netralkan berkas pemeriksa setelah selesai** — ia membocorkan
   lingkungan internal (menimpa isinya dengan `http_response_code(404)` lebih andal daripada menghapus).
2. Tulis endpoint memakai `lib-net.php` bersama (timeout, UA, cache ke /home/databotm/x402-cache).
3. **Uji lokal dulu** dengan seam `X402_DEV=1` + `$_SERVER['REMOTE_ADDR']='127.0.0.1'` + include berkas +
   `ob_start()`. Jebakan: PHP CLI VPS ini TANPA GD → uji imagestats lokal selalu fatal; hosting punya GD.
   Karena itu: beri penjaga `function_exists('imagecreatefromstring')` supaya endpoint tidak pernah fatal.
4. Unggah + daftarkan manifest (`daftar_produk.py`), lalu **verifikasi hidup: tiap berkas harus balas 402**
   — 500 berarti ada fatal. Baru setelah itu bayar 1-2 endpoint TERISIKO untuk membuktikan logikanya jalan
   di hosting (imagestats = jalur GD, sanctions = indeks 2,96 MB). Bukti: tx `0xc9a1dbc9…` (imagestats,
   png 272x92) dan `0xc60af1a8…` (sanctions, exact_match true).

## Jebakan lain
- Membaca manifest lewat HTTP bisa memberi angka BASI (edge cache `s-maxage=10`, stale-while-revalidate 30).
  Baca berkasnya langsung via MCP untuk angka sebenarnya.
- Sebagian entri lama di manifest memakai kunci `maxAmountRequired` tanpa `amount`; ringkasan harga harus
  tahan KeyError.
- Endpoint yang mengambil URL dari pengguna (imagestats) WAJIB punya pagar anti-SSRF: tolak skema selain
  http/https dan tolak IP privat/reservasi lewat `gethostbynamel` + `FILTER_FLAG_NO_PRIV_RANGE`.
