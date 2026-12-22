# Nambah jaringan RH/Pons V2 ke bot sniper Solana (hoodsniper)

## KENAPA GAK BISA ON-CHAIN
Pons V2 (Robinhood Chain, chainId **4663**, RPC `https://rpc.testnet.zenith...`
bukan — pakai `robinhood-rpc.publicnode.com`) itu **bonding curve KUSTOM**,
bukan Uniswap V2/V4 standar: gak ada `getReserves()` yang bisa dibaca.
Token yang baru lahir **BELUM keindeks DexScreener** (diuji: 0 dari 8).
Solusinya: **API publik frontend-nya sendiri**.

```
GET https://ponsfamily.com/api/launches     # publik, tanpa auth, tanpa captcha
    -> { items: [ {..40 peluncuran terbaru..} ] }   # limit/offset DIABAIKAN
```

Field penting per item:
```
address        CA (0x…, 40 hex)
protocol       "v2"            <- filter kategori V2 di sini
symbol, name, description, artwork
deployer       wallet dev
curve          kontrak kurva (bukan pool)
pool, poolId   NULL selama masih di kurva; terisi setelah lulus kurva
priceUsd, marketCapUsd, raisedQuote, raisedUsd, progress, thresholdQuote
tradeCount, createdAt (unix), launchedBlock, stage ("curve"), graduatedAt
socials{twitter, telegram, website, discord, farcaster}
creatorTaxBps  pajak creator (mis. 200 = 2%)
```

Rincian per-token: `GET /api/launches/<alamat>` -> 200 JSON token itu.

## JEBAKAN SOSIAL (WAJIB DIBERSIHIN)
`socials.twitter` sering **PLACEHOLDER**, bukan akun:
```
https://x.com/#0x1a4aBF46D0CE5456dD2Abda72eeFE3A2f7967777   <- fragmen #0x
https://x.com/XFreeze/status/2107928043289542784            <- link POST, handle = segmen 1
```
Kalau `"#0x"` ada di URL -> dianggap **TIDAK PUNYA X** (kalau lolos, gate umur X
bakal ngecek handle sampah dan gagal aneh-aneh).
`socials.website` juga sering **BUKAN website proyek** (t.co, link X, DEX-nya sendiri).
Sampel 40 peluncuran: X beneran **33/40**, website beneran **19/40**.

## KONVERSI ANGKA (satuan internal bot)
Bot pakai `harga` = SOL per UNIT MENTAH dan `mcap_usd = harga x 1e6 x hargaSOL`.
Biar mcap bot == `marketCapUsd` Pons **persis**:
```
harga = marketCapUsd / (1e6 * hargaSOL)
likuiditas_usd = raisedUsd        # dana yang masuk kurva = likuiditas nyata
```
Sudah diuji 6/6 token: mcap bot == mcap API, liq cocok. `raisedUsd` gak selalu
<$1k (contoh: $2.008 / $3.858 / $8.973) jadi filter liq $1k tetap kepakai.

## TITIK SAMBUNG (4 file, panel & mesin beli TIDAK disentuh)
1. `sniper/chains/pons.py`   BARU: snapshot cache 2,5s (1 tarikan dipakai
   bareng telinga + pembaca harga), `meta_dari()` (bentuk kunci `_ok/_x/_web/_tg`
   SAMA seperti `intel/meta.fetch_metadata`), `kurva_dari()`, `handle_x()`, `website()`.
2. `sniper/ears/pons.py`     BARU: poll `/api/launches` -> alamat belum pernah
   dilihat -> `TokenEvent(chain='robinhood', source='pons', raw={meta, pons,
   start_mcap_usd})`. Peluncuran saat bot nyala **ditandai lama dulu** (jangan spam 40).
3. `sniper/chains/mcap.py`   `kurva_sumber()`: cabang `sumber == "pons"`.
4. `sniper/gates/__init__.py` (a) metadata dibaca dari `te.raw['meta']` kalau ada
   (token RH gak punya uri gaya pump.fun) + `g0.ok` terima itu.
   (b) gerbang **g4 dev** & **g5 audit mint/freeze dilewati** kalau
   `te.chain != 'solana'` (keduanya khas SPL Token) — alasannya tetap dicatat,
   jangan diam-diam.
   (c) `pons_skip_x` (default `false`) = aturan SAMA PERSIS pump.fun.
5. `sniper/orchestrator.py`: rakit/jalankan/hentikan telinga, label kategori
   (`pons` -> 🦄 PONS V2), log MASUK, dan **2 PAGAR PENTING**.

## 2 PAGAR WAJIB (kalau lupa = bot nembak pakai mesin Solana)
Koin RH **TIDAK BOLEH** masuk antrean beli — mesin beli bot ini cuma Solana.
Ada **DUA** tempat yang dorong ke antrean, dua-duanya harus dipagar:
```
_rute_mcap()    -> self.queue.push(te, v)        # jalur langsung
_worker_mcap()  -> self.queue.push(te, d["v"])   # jalur MCAP-LOLOS (gampang kelewat!)
```
Jalur kedua yang paling gampang kelewat: koin yang dipantau lalu naik +8%.
Ganti dengan notif "🔥 SIAP TEMBAK (Pons/Robinhood)" + `return`, JANGAN push.
Bukti wajib: `grep "ANTREAN BELI" log | grep -c robinhood` harus **0**.

## JEBAKAN TANGGAL RDAP (bikin domain BARU ditolak)
Python 3.10 `datetime.fromisoformat()` cuma nerima desimal detik **3 atau 6 digit**.
RDAP kadang ngasih **1 digit**: `2026-10-08T08:25:56.0Z` -> ValueError ->
bot nolak dengan alasan "tanggal RDAP aneh" **padahal domain baru = paling lolos**
syarat umur. Normalisasi dulu sebelum parse:
```python
_isox = re.sub(r"\.(\d+)", lambda m: "." + (m.group(1) + "000000")[:6], str(iso))
ts = datetime.fromisoformat(_isox.replace("Z", "+00:00")).timestamp()
```
Ini ngefek ke SEMUA sumber (pumpfun/stonkfun juga), bukan cuma Pons.

## CARA UJI SEBELUM RESTART (jangan cuma compile)
- Uji hitungan: rakit TokenEvent dari data live -> `kurva_sumber` -> bandingkan
  `mcap_usd` bot vs `marketCapUsd` API (harus sama, toleransi <0,5%).
- Uji gerbang: `GateRunner(idx.Index("data/uji-index.db"), cfg)` -> `vet(te)` ->
  cetak alasan per gerbang. **Pakai indeks TERPISAH lalu hapus** — indeks produksi
  nyatet pemakaian X/domain (kalau ketulis, koin asli bisa kena "reuse" palsu).
- `mcap_usd` ada di `gates/antirug.py` (`AR.mcap_usd`), **bukan** di `chains/mcap.py`.
- `TokenEvent` TIDAK diimpor di `orchestrator.py` — anchor patch jangan pakai baris itu.
- Emoji di `kat = {...}` itu **literal** (🦍/🐸), di `emo = {...}` **escape** (\U0001F98D).
  Salah pilih = patch "anchor 0x".

## AUDIT SUMBER "cuma pump.fun yang ke-scan" (8 Okt 2026)

Saat operator bilang satu sumber launchpad "gak muncul" padahal sudah dipasang,
cek berurutan — JANGAN langsung curiga telinganya mati:

1. **Heartbeat telinganya sendiri.** Telinga hidup selalu nulis
   `[ear:<nama>] x N baru · M masuk scan · K skip · E error` tiap ~60 detik.
   `0 baru` = chain-nya SEPI, bukan rusak — tapi pastikan dengan menambah umur
   peluncuran terakhir ke heartbeat (`peluncuran terakhir di chain: 27.5 jam
   lalu`). Ambil `max(createdAt)` dari SELURUH snapshot, bukan item pertama:
   daftar API tidak terurut, item pertama bisa tampak 34 hari lalu padahal
   item terbaru cuma 27 jam lalu.
2. **Gerbang per-sumber yang menolak massal** (penyebab tersering). Baca log
   `[GUGUR] ... g?_...` untuk sumber itu:
   - **Domain platform di metadata**: stonkfun menulis `raydium.io` di hampir
     semua koinnya -> gerbang umur domain menolak `domain raydium.io umur 2080
     hari (> 20 hari)`. Fix: daftar `PLATFORM_DOMAINS` di `gates/domain_age.py`;
     domain di daftar itu DILEWATI (bukan website token).
   - **Setelan wajib-domain**: `sf_domain_wajib=True` mematikan bypass "tanpa
     website" khusus stonkfun — padahal koin Raydium LaunchLab hampir semua
     memang tanpa website -> semuanya gugur `token tanpa website`. Set
     `sf_domain_wajib=False` kalau koin stonkfun harus benar-benar masuk;
     buktikan lewat banner startup (berubah jadi "kalau gak ada website ->
     syarat domain dilewati").
3. **Baca arti kode tolakan**: `[MASUK]` = lolos masuk gerbang; `g2_domain` =
   ditolak umur/website; `g3_x_reuse` = akun X sudah dipakai token lain — ini
   artinya domain-nya SUDAH lolos, jadi perbaikan domain-nya berhasil.

## CEPAT: jangan menunggu di jalur gerbang

- Info PEMEGANG (`getProgramAccounts`, 1-3 detik) tidak dipakai gerbang mana
  pun, hanya tampilan (`holder_extra` dibaca `_blok_koin`). Pindahkan ke latar
  belakang (`asyncio.create_task`) supaya jalur gerbang tidak ikut lambat.
  Buktikan dulu dengan `grep -rn holder_extra sniper/` bahwa ia hanya dipakai
  di jalur tampilan.
- Interval "lebih cepat" yang tetap aman: `mcap_poll_sec` 6 -> 4 detik (harga
  SOL sudah di-cache 15 detik), `stonkfun_poll_sec` 45 -> 25 detik.
- Tampilan angka duit harus jujur: 0/kosong = `gak kebaca` / `kurva kosong`,
  JANGAN `$0` — operator membaca `$0` sebagai "eror".

## HASIL LIVE (8 Okt 2026)
Telinga Pons: 5-8 peluncuran baru/5 menit, 0 error, `[SCAN-BARU] [robinhood/pons]
WRAITH skor 60 < 80 — masuk daftar scan (dikirim ke chat, TIDAK dibeli)` =
hasil Pons nyampe Telegram ✅, RH di antrean beli = 0 ✅, jalur Solana utuh ✅.
Contoh gerbang nyata: X @useparloa umur 0,4 hari LOLOS tapi domain parloa.com
umur 2.809 hari DITOLAK — jadi filter emang jalan apa adanya (bukan dipelintir).
