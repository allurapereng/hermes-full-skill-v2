# Studi koin LAYAK BELI: mana yang naik, mana yang mati (hoodsniper)

Studi 10 Okt 2026 atas 1.344 koin yang bot tandai LAYAK BELI (rentang ~23 jam).
Tujuan: cari ciri koin yang benar-benar naik, supaya bisa menyaring sebelum beli.

## Cara ambil data (jalur yang BISA, sudah terbukti)

1. `data/layak.jsonl` = tiap vonis LAYAK: `t` (epoch detik), `mint`, `sym`,
   `chain`, `web`, `umur_d` (umur domain, hari), `x`, `umur_x` (umur akun X,
   TAHUN), `skor`. Ini tulang punggung sampel.
2. **DexScreener** `GET /latest/dex/tokens/<mint1,mint2,...>` (sampai 30 mint per
   panggilan, limit longgar): `pairAddress`, `pairCreatedAt`, `marketCap`,
   `priceChange.h1/h6/h24`, `volume.h24`, `txns.h24`, `liquidity.usd`,
   `dexId` (`pumpfun` = masih di kurva, `pumpswap`/`raydium`/`meteora` = lulus).
   Filter: `vol > 0` saja yang dianggap berpool.
3. **JANGAN join mcap-notif lewat simbol + selisih waktu ketat**: notifikasi bot
   bisa tertunda lama (antrean/flood), jadi `|t_log - t_layak| <= 300s` cuma
   nyangkut ~240 dari 1.344. Kalau perlu mcap saat notif, hitung dari candle:
   `mcap0 = mcap_kini * (harga_notif / harga_kini)`.
4. **GeckoTerminal** `GET /api/v2/networks/solana/pools/<pool>/ohlcv/minute?aggregate=1&limit=1000&currency=usd&token=base&before_timestamp=<created+60000>`
   -> candle sejak detik rilis: `debut = candle[0].open`, `puncak = max(high)`,
   `harga_notif` = candle terdekat epoch `t`. Dari situ: `kali_puncak_rilis` =
   puncak/debut, `kali_puncak_notif` = puncak/harga_notif.
   **`limit=120` itu JEBakan — pakai `limit=1000`.** `before_timestamp` satuannya
   DETIK, jadi `created+60000` = +16,7 jam; dengan `limit=120` server mengembalikan
   120 menit TERAKHIR dari jendela itu = [created+14,7j s/d +16,7j]. Spike peluncuran
   KELEWAT dan puncak jadi palsu rendah (terukur 1,46x padahal rekaman sendiri 2,91x).
   `limit=1000` tetap SATU panggilan per koin tapi menutup SELURUH umur koin (terukur
   n_candle 137-289, bentang 977-989 menit). Candle GT cuma ditulis saat ADA transaksi
   -> history pendek = koin mati muda, bukan error/rate-limit.
   **BATAS GT tanpa API key: ~6 panggilan/menit per IP.** Nembak barengan
   (2 proses) bikin 429 massal; 429 -> tidur 45 s lalu ulang, maks 3x, dan
   JANGAN tulis baris gagal (biar bisa dicoba ulang run berikutnya).
   Sumber lain MATI: `frontend-api.pump.fun` 530, `api.pump.fun` 530,
   `frontend-api-v3` 404, `io.dexscreener.com/dex/chart/...` 403.

## Temuan (data nyata)

- 1.344 koin LAYAK / 23 jam. 1.179 (88%) punya pool; **165 (12%) tidak pernah
  punya pool = mati di kurva**.
- **90,7% masih `pumpfun` (belum lulus kurva)**; cuma 9% lulus (pumpswap 106,
  meteora 3, raydium 1). Lulus kurva = syarat hampir wajib buat naik besar:
  10 dari 10 koin >=5x semuanya `pumpswap`.
- Sekarang vs rilis (~$5k mcap dasar): **median 0,61x**, 92,7% di bawah 1x,
  cuma **1,9% masih >=2x**, **0,8% >=5x**. Ini BATAS BAWAH "pernah naik",
  karena koin yang pump lalu jatuh tidak terhitung.
- **SKOR BOT TIDAK MEMILIKI DAYA PREDIKSI**: band skor 80-90 -> 0 dari 19 koin
  (di subset presisi) dan 0 dari 84 (sampel penuh) capai >=2x; skor <60 malah
  5,9% (terbaik). Jangan jadikan skor sebagai penyaring utama.
- Band yang nyata (subset presisi 240 koin, baseline >=2x = 3,3%):

| Ciri saat notif | n | >=2x | median akhir |
|---|---|---|---|
| umur akun X >7 hari | 34 | **14,7%** | 0,81x |
| umur akun X <=6 jam | 115 | 2,6% | 0,76x |
| likuiditas >$3k | 35 | **11,4%** | 0,22x |
| likuiditas <$300 | 88 | 1,1% | 0,94x |
| pemegang >60 | 23 | **13,0%** | 0,30x |
| pemegang <10 | 108 | 1,9% | 0,93x |
| mcap notif >$20k | 15 | **13,3%** | 0,09x |
| mcap notif <$5k | 146 | 1,4% | 0,90x |
| umur X 1-7 hari | 48 | 0% | - |

- Pola besar: koin "traksi" (X tua + liq gede + banyak pemegang) memang lebih
  sering >=2x, TAPI setelah pump mereka jatuh paling dalam (median akhir
  0,09-0,30x). Koin mikro baru justru lebih stabil di ~0,9x tapi hampir tak
  pernah naik. Artinya: kalau beli koin traksi -> WAJIB take-profit cepat;
  kalau beli koin mikro baru -> peluang naik ~1-2%.
- Umur domain (`umur_d`) dan volume24/mcap TIDAK memisahkan pemenang
  (volume>=5x mcap 3% vs sepi 2%).

## Operasional sweep panjang (kena tiap daur-ulang sesi)

- **Sweep WAJIB RESUME-able**: lewati mint yang sudah ada di file hasil. Tanpa itu,
  tiap proses mati harus mengulang 1.100+ koin x ~6 panggilan/menit dari nol.
- **Jalankan TERLEPAS dari sesi.** Proses `background` biasa kena SIGTERM (exit 143)
  begitu sesi Hermes didaur-ulang/kompaksi. Pakai `setsid` + `persist_on_release`;
  kalau masih mati, pindahkan ke PM2.
- **Bereskan duplikat lewat PID, jangan `pkill -f`.** `pkill -f tools/<skrip>.py`
  mencocokkan command line perintah itu sendiri -> keluar `-15` tanpa membunuh apa pun.
  Catat PID saat menyalakan, lalu `kill <pid> <pid>`. Sweep dobel = rebutan kuota GT =
  429 massal yang tampak seperti "API rusak".
- Sanity check sesudah nyala: jumlah baris hasil NAIK, dan mutu jendela benar
  (mis. `n=42/96 mnt` untuk koin muda = seluruh umurnya, bukan sisa 2 jam).

## Jendela TAHAN: berapa lama sebenarnya harus ditahan (dari rekaman sendiri)

Pertanyaan operator "kalau beli di detik notif lalu jual N detik kemudian, koin mana yang
cocok" dijawab dengan KURVA REKAMAN SENDIRI, bukan candle pihak ketiga.

- Sumber: `data/pumpdump-sejarah.json` -> `{sejarah: {mint: [[ts, mcap], ...]}, kena, meta}`.
  Sampel ~15 detik, sampai ~240 sampel/koin (~1 jam) — cukup untuk semua jendela <= 60 menit,
  dan TIDAK kena kuota API karena sudah terkumpul di disk.
- **Kurva DATAR = benar-benar nol transaksi, bukan data rusak.** Sumbernya Jupiter `price/v3`
  = harga transaksi TERAKHIR; tanpa trade harga tidak bergerak. Kurva datar sejak notif artinya
  koin itu memang tak bisa dijual untung.
- **Pisahkan 'datar' dari 'bergerak' sebelum menghitung winrate.** Mencampur keduanya membuat
  median selalu +0,00% dan seluruh sinyal tenggelam.
- **Kurangi biaya round-trip sebelum menyimpulkan** (slip masuk 3% + keluar 4% = 7%): koin datar
  yang terbaca "median 0%" itu nyatanya -7%.

Hasil terukur (874 koin LAYAK BELI yang punya kurva; 100 di antaranya benar-benar ada transaksi):

| jendela | semua: menang / median | ada transaksi: menang / rata |
|---|---|---|
| 75 detik | 0,7% / +0,00% | 6,0% / -0,94% |
| 5 menit | 1,4% / +0,00% | 12,2% / +0,65% |
| 15 menit | 2,2% / +0,00% | 19,0% / +1,03% |
| 30 menit | 1,9% / +0,00% | 16,3% / -1,70% |
| 60 menit | 2,4% / +0,00% | 21,6% / -0,94% |

- **Nol dari 877 koin pernah menyentuh +20% dalam 75 detik.** Jendela mikro (<5 menit) secara
  struktural rugi: peluang geraknya nol sementara biaya tetap dibayar.
- 15 menit = jendela pertama dengan harapan positif pada koin yang ada transaksi; pemenang
  nyatanya sampai +169% (puncak +330%) dan +152%.
- Filter yang memisahkan (n kecil — perlakukan sebagai hipotesis): 60 detik pertama sudah naik
  +5..+15% -> 2/2 menang, median +84%; umur web & X 7-61 jam -> 36%/30% menang (vs 16% di 0-1
  jam). **Skor bot tetap tidak memisahkan** (pemenang tersebar di skor 59-99).
- Alat: `tools/analisa_75s_layak.py` (satu jendela + bucket skor/umur/mcap/sumber),
  `tools/analisa_75s_bergerak.py` (pemisahan datar vs bergerak + probe aktivitas),
  `tools/analisa_jendela_tahan.py` (tabel multi-jendela + puncak/dasar per jendela).

### Mengecek koin yang HIDUP sekarang (probe aktivitas, tanpa API key)

`GET https://api.dexscreener.com/latest/dex/tokens/<mint>` -> baca `priceChange.m5/h1`,
`txns.m5.buys/sells`, `volume.m5`. **`liquidity.usd` sering terbaca 0 untuk koin yang masih di
kurva — itu "belum terindeks", JANGAN dibaca "tanpa likuiditas";** sinyal hidup yang sah = ada
`txns.m5` di DUA sisi. Jangan pakai GeckoTerminal untuk cek live: `/tokens/<mint>/pools` sering
balas `{"data":[]}` untuk koin baru DAN kena 429 keras (kuota ~6 panggilan/menit) — sisakan
kuota GT untuk studi historis.

### Bentuk jawaban yang diminta operator

Tabel angka dulu (per jendela, lalu per kelompok ciri), baru VERDICT EKSPLISIT — termasuk
"tidak ada satu pun yang cocok" kalau datanya begitu; jangan dipaksa merekomendasikan koin demi
terlihat berguna. Sesudah verdict: profil koin yang punya harapan positif, kandidat yang HIDUP
saat itu beserta angka `txns/vol`-nya, lalu TAWARKAN perubahan gerbang/jendela SIM — tunggu GAS,
jangan langsung mengubah gerbang beli.

## Alat yang ditinggalkan

- `tools/analisa_layak_pasar.py` -> `data/analisa-layak-1pasar.jsonl` (tahap 1,
  DexScreener, semua koin, cepat).
- `tools/analisa_layak_puncak.py [maks]` -> `data/analisa-layak-2puncak.jsonl`
  (tahap 2, GeckoTerminal, RESUME-able, lambat ~6/menit).
- `tools/analisa_layak_laporan.py` (tahap 3, laporan gabungan).
