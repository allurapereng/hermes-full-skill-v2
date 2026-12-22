# Sumber data & jebakan (hasil uji langsung)

## DEX PAID / FREE — sumber TERCEPAT, tidak lewat Telegram

`PAID` = token muncul di salah satu dari tiga daftar resmi Dexscreener.
Murni HTTP, ~0,05-0,3 detik, tanpa kuota Telegram:

    https://api.dexscreener.com/token-boosts/latest/v1
    https://api.dexscreener.com/token-boosts/top/v1
    https://api.dexscreener.com/token-profiles/latest/v1

Ketiganya MEMUAT `chainId: "robinhood"` (bukan cuma Solana), jadi koin
Robinhood pun bisa dinilai tanpa @tokenscan. Cache daftarnya 60 detik —
tanpa cache, 3 request per koin -> ratusan per menit -> kena rate limit.

Sinyal PAID (terverifikasi vs @tokenscan):
- `pair.info.header` (banner Enhanced Token Info)
- `pair.info.boosts`
- muncul di salah satu dari tiga daftar di atas

Uji akurasi cek daftar vs `info.header` per-token: Solana 10/10 cocok,
Robinhood 3/3 cocok. Kasus `header=true` -> tokenscan bilang `[PAID]` 3/3.

## Dexscreener PUNYA jaringan Robinhood (jangan salah simpul)

`api.dexscreener.com/latest/dex/tokens/<0x...>` NORMAL mengembalikan pair
untuk koin Robinhood: `chainId: "robinhood"`, `dexId: "uniswap"`, lengkap
dengan likuiditas/mcap/volume DAN `info.header`, dalam ~0,05-0,3 detik.

Yang `pairs: 0` itu koin yang MASIH DI KURVA (belum punya pool Uniswap) —
BUKAN berarti chain-nya tidak didukung. Kesimpulan lama "Dexscreener tidak
punya Robinhood" itu SALAH dan pernah bikin seluruh kolom pasar kosong.

Halaman web `dexscreener.com/robinhood/...` diblokir Cloudflare (403) dari
server, tapi API-nya jalan. Pakai API.

## Cadangan kalau koin belum punya pool (masih di kurva Pons)

1. `api.hoodexplorer.io/api/token/<ca>` -> nama, symbol, decimals,
   total_supply, price_usd, market_cap_usd/fdv_usd, liquidity_usd,
   volume_24h. Tanpa batas laju, TAPI masih `null` sampai koin keindeks.
2. `api.shrine.trade/rh/api/token/<ca>` -> on-chain Pons curve:
   `quoteReserve`, `tokenReserve`, `pairToken`, `phase`.
   SELALU ada sejak detik pertama -> harga = quoteReserve/tokenReserve.
3. GeckoTerminal `api.geckoterminal.com/api/v2/networks/robinhood/...`
   (jaringan `robinhood` ada di halaman 3 daftar `/networks`). Datanya sama
dengan hoodexplorer, tapi SERING 429 dari IP VPS -> pembatas laju + cache.
4. Supply/MC: `totalSupply()` + `decimals()` via KOLAM RPC (`app/rpc.py` ->
   proksi lokal `http://127.0.0.1:8546`; chainId 4663 = 0x1237).
   `0x18160ddd` = totalSupply, `0x313ce567` = decimals.
   JANGAN panggil `4663.rpc.thirdweb.com` langsung: diukur hanya 1 dari 12
   permintaan lolos (429 "public-good RPC with strict rate limits") — akibatnya
   pemeriksa umur/authority gagal senyap dan koin lama lolos ke notif.

### JEBAKAN BESAR: pairToken bukan selalu ETH
Kurva Pons bisa dipasangkan dengan token ERC-20 lain. Uji nyata: koin
ber-`pairToken` ORBIO dihitung dengan harga ETH menghasilkan likuiditas
**$188 juta** padahal aslinya **~$3,2 ribu** — salah 60.000 kali.
Aturan: kalau `pairToken` bukan `ETH`/`WETH`/kosong, ambil harga USD
pasangan itu (hoodexplorer dulu, GT cadangan) lalu kalikan.
`quoteReserve` dalam wei -> bagi 1e18 dulu.
Cek waras: bandingkan dengan hoodexplorer/GT; beda >100x berarti salah.

## Mint & Freeze Authority untuk EVM (ERC-20) — jangan tulis "n/a"

Menulis `n/a ERC-20` artinya TIDAK memeriksa apa pun, padahal ERC-20 bisa
punya fungsi mint dan bisa punya blacklist/pause (pembekuan). Cara periksa
yang benar (RPC, tanpa API key, ~0,2 detik):

1. `eth_getCode` -> bytecode kontrak.
2. Cari selector fungsi berbahaya DENGAN POLA DISPATCHER, bukan cocok 4 byte
   mentah (4 byte acak sering muncul kebetulan di bytecode):
   `63<selector>14` (PUSH4+EQ) atau `63<selector>80` (PUSH4+DUP1).
3. `owner()` -> kepemilikan HANYA boleh dianggap lepas kalau panggilan itu
   BERHASIL dan mengembalikan `0x000...0`. Panggilan yang gagal/revert BUKAN
   bukti lepas — dulu persis di sini bugnya: `lepas = (owner == "")` membuat
   SETIAP kontrak yang gagal dibaca dihijaukan tanpa bukti.

Kesimpulan: mint_off True HANYA kalau bytecode tidak punya fungsi mint, atau
`owner()` TERBUKTI `0x000...0`; False kalau owner masih bisa mint. Freeze_off
sama untuk blacklist/freeze/pause. Alamat non-kontrak / bytecode tak terbaca ->
`None`, tapi coba `eth_getCode` sekali lagi dulu dan simpan hasil yang sudah
didapat (bytecode praktis tak berubah) supaya kueri ulang tidak pernah gagal —
kegagalan sesaat tidak boleh muncul sebagai baris `❔ [?]` di notif.

Butuh keccak-256 untuk menghitung selector, dan `pycryptodome`/`eth_utils`/
`pysha3` sering TIDAK terpasang. Tulis sendiri keccak-256 murni Python
(~70 baris, padding 0x01 — BUKAN padding SHA3 0x06) lalu VERIFIKASI ke
vektor uji resmi: keccak256(b"") harus mulai `c5d2460186f7233c...`,
keccak256(b"abc") mulai `4e03657aea45a94f...`, dan
`transfer(address,uint256)` harus `a9059cbb`. Selector hasilnya harus cocok
dengan nilai publik: `mint(address,uint256)`=0x40c10f19, `owner()`=0x8da5cb5b,
`pause()`=0x8456cb59.

### Cara membuktikan cek authority benar-benar bekerja (SOLANA)
Jangan percaya kalau semua koin hasilnya "Revoked" — bisa jadi cuma default.
Uji dengan koin yang PASTI punya authority aktif: USDC
(`EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`) dan USDT
(`Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB`) HARUS muncul `Active`
untuk mint DAN freeze; BONK (`DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`)
harus `Revoked`. Kalau USDC tampil Revoked, ceknya bohong (default).

## @tokenscan punya KUOTA per akun — hanya berlaku KALAU diaktifkan lagi
**Status sekarang: DIMATIKAN** (`TOKENSCAN_ON=0`). Audit dihitung sendiri dari
rantai; permintaan ke @tokenscan terukur cuma ~1/3 dijawab, sehingga tiap koin
menunggu balasan yang sering tak datang. Bagian di bawah disimpan untuk kalau
fitur ini dihidupkan kembali — jangan jadikan @tokenscan sumber utama audit.

Gejalanya: bot DIAM tanpa pesan apa pun (bukan error, bukan FloodWait).
Uji: 10 CA dikirim 25 detik sekali -> hanya 5 dibalas; setelah burst,
semua permintaan berikutnya didiamkan beberapa menit.

- Jangan pernah "tanpa batas laju" — makin ngebut, makin banyak yang didiamkan.
- Backoff: 2x diam berturut -> mundur 15s, 30s, 60s, 120s.. maks 10 menit.
- JANGAN menunggu lama sebelum kirim notif. Pola benar: tunggu sekilas
  (5s) -> kirim notif -> saat balasan telat datang, PERBARUI pesan notif
  itu (`editMessageText`). Jadi cepat DAN akurat.
- tokenscan hanya boleh MENGISI kolom yang kosong, jangan menimpa angka
yang sudah benar (likuiditas Robinhood-nya pernah `$1` padahal ribuan).

### Jebakan pemjodoh balasan tokenscan
- Balasan berisi link `?start=scan-<MINT>`; MINT bisa alamat EVM `0x...`.
  Regex base58 Solana saja GAGAL -> penunggu tak pernah cocok, semua timeout.
  Pakai `scan-((?:0x)?[0-9A-Za-z]{32,44})`.
- tokenscan menulis alamat EVM dengan HURUF KECIL -> normalkan `.lower()`
  di kedua sisi.
- Poller membaca 20 pesan terakhir tiap 2 detik; simpan set id pesan yang
  sudah dilihat, kalau tidak balasan lama dibaca berulang dan membanjiri log.
- Filter badan pesan: harus ada `Token Stats` atau `Audit`.

## Sesi Telethon: JANGAN pakai salinan sesi yang sama
Dua klien dengan auth key yang sama membuat Telegram hanya mengirim update
ke SALAH SATU. Akibatnya tiap kali proses lain (tg-user) terhubung, update
tokenscan milik solscan dicuri dan hasilnya timeout massal.
Aturan: untuk membaca pesan pakai `get_messages` (itu request, aman), dan
jangan biarkan sesi lain terhubung lama saat solscan jalan.
