# Gelombang produk ON-CHAIN (pabrik4) — resep + jebakan

Sumber ide: **sinyal permintaan dari data penjualan sendiri**. Dua pembeli luar (0x171d8021b98c…,
0xd29314496d…) membelanjakan 16 tx hanya pada produk on-chain/market/guard (onchain, polymarket, rpc,
gas, guard, bestroute, domain, ip) — bukan alat bantu developer yang murah. Gelombang baru disusun dari
sinyal itu, bukan dari selera.

## Aturan isi produk on-chain agar layak dibeli
1. **Angka dibaca langsung dari kontrak** (eth_call / storage / bytecode), bukan dari agregator pihak
   ketiga — lebih tahan mati dan lebih murah (1-6 panggilan RPC per permintaan).
2. **Sebut apa yang dibaca + batasnya** di field `catatan`. Contoh jujur: `largest accounts` Solana
   tersedia, pemegang EVM tidak (butuh pengindeks) → tulis apa adanya, jangan mengarang angka.
3. **Deterministik**: hasil sama untuk input sama. Hindari sumber dengan pacing/pagar (Merkl 1 req/detik,
   Relay 429) kecuali untuk produk yang memang tabel.
4. **Satu pembayaran = satu round-trip**: bundle yang sering dipakai bersama (gas+blok+proxy+saldo)
   dijual sebagai satu produk `chainbundle` $0,005 supaya agen tak perlu 4 pembayaran.
5. Harga tetap di bawah p25 kelasnya: $0,001 (meta/blok/selector) · $0,002 (saldo/izin/tx/lookup) ·
   $0,003 (analisis: pool, dampak, vault, rug, reentrancy, proxy) · $0,005 (bundle).

## Daftar slot yang terbukti berguna (22 produk, /root/ladang-dana/x402-new/pabrik4.py)
`ownerpriv` `tokenmeta` `contractsource` `proxycheck` `selectordb` `approvalscan` `multisigcheck`
`walletscan` `uniswappool` `priceimpact` `liquiditycheck` `blockinfo` `txlookup` `vaultcheck`
`timelockcheck` `defibundle` `reentrancyscan` `rugsignals` `soltoken` `vestingscan` `airdropscan`
`chainbundle`.
Rantai didukung: base, ethereum, arbitrum, optimism, polygon, bsc (RPC publicnode) + Solana mainnet-beta.
Alamat factory V2 per rantai ada di `uniswappool`/`liquiditycheck` — jangan disalin dari ingatan, ambil dari
file pabrik.

## Jebakan yang benar-benar menggigit (semua terbukti di lapangan)
1. **JANGAN `strtoupper()` alamat sebelum regex.** `0x…` menjadi `0X…` sehingga `/^0x[0-9a-fA-F]{40}$/`
   gagal dan endpoint balas `bukan_alamat` walau alamatnya sah. Normalisasi hanya dengan `trim()`, dan
   bandingkan alamat dalam huruf kecil di dalam PHP.
2. **Manifest hosting punya cache.** Skrip sendiri (`requests.get` tanpa cache-buster) membaca manifest
   LAMA sehingga produk baru dianggap "sudah terdaftar". Selalu `?cb=<epoch>` saat membaca manifest/katalog
   milik sendiri — baik di penyemai maupun di pendaftar.
3. **Manifest ada di DUA jalur** dan keduanya harus ditulis: `/x402/.well-known/x402.json` (dipakai
   crawler yang menempel ke path x402) dan `/.well-known/x402.json` di akar domain. Kalau hanya satu yang
   ditulis, separuh katalog melihat versi basi.
4. **`getPair` di rantai yang salah menghasilkan `pool_tidak_ada`** — Uniswap V2 nyaris tak dipakai di
   Base; pool V2 yang berisi nyata ada di Ethereum (mis. SHIB/WETH `0x811beEd0119b4AfCE20d2583EB608C6F7AF1954f`).
   Untuk uji produk pool, pakai Ethereum lebih dulu.
5. **`eth_getLogs` diblokir** di sebagian RPC publik → produk yang butuh daftar pemegang tidak dibuat;
   ganti dengan konsentrasi berbasis `balanceOf` pool terhadap `totalSupply` (proxy jujur, ditulis apa adanya).
6. **Balasan string ABI itu `[offset][PANJANG][data…]` — panjang ada di char 66, data di char 130** (setelah
   prefiks `0x`); memakai 130/194 (satu word terlalu jauh) membuat SELURUH token melaporkan `name`/`symbol` =
   `null` — terukur pada USDC, DEGEN, dan WETH sekaligus, sementara `decimals`/`totalSupply` benar, dan **tanpa
   satu pun galat**. Cacat ini hanya kelihatan kalau hasilnya dibandingkan dengan kenyataan, jadi setiap dekoder
   balasan kontrak wajib dibuktikan pada 2 contoh yang jawabannya diketahui (USDC → `USD Coin`/`USDC`) SEBELUM
   dipasang di produk berbayar. Cara baca yang sama berlaku untuk `VERSION()` gaya Safe dan fungsi pengembali string
   lain (mis. `symbol()` di `approvalscan`/`vaultcheck`).
7. **Reuse markup/decoder antar produk lewat pabrik, bukan salin-tempel**: perbaikan offset di atas menyentuh
   empat produk sekaligus karena semuanya lahir dari `bikin()`/pabrik yang sama — kalau logika kontrak disalin
   manual per berkas, satu perbaikan harus diulang di setiap berkas dan hampir pasti ada yang tertinggal.

## Daftar pintu yang benar-benar menerima produk on-chain baru
`connskill` menerima payload `{url, description, price, category, contact, name}` → `200 {ok:true, x402Verified:true,
status:pending}`; `UVD`, `Dexter`, `Questflow`, `hive402`, `blockchainiq`, `agenttools`, `market402` menerima
borongan per rute; pintu **per-origin** (satu layanan per origin) tidak menerima borongan dan dijelaskan di
`references/registrasi-pintu-dan-kuota.md`. Setelah mendaftar, **semai Bazaar**: Bazaar mengindeks resource
begitu ada PENYELESAIAN lewat fasilitator, jadi bayar harga terkecilnya sekali per produk baru (pembayar = payTo
kita sendiri ⇒ biaya bersih ≈ 0, gas dibayar fasilitator) lalu verifikasi lewat filter `payTo=`.

## Gerbang sebelum sebuah produk dianggap "jadi"
`php -l` → unggah → **uji lewat jalur-dalam `x-dalam`** (bukan bayar) → wajib `ok:true` + `result` berisi →
**cocokkan 2-3 hasil dengan kenyataan** (nama/symbol token nyata, angka blok nyata) → baru masuk manifest →
isi demo gratis → daftarkan ke pintu + **semai Bazaar** (penyelesaian nyata lewat fasilitator; payer =
payTo sehingga biaya bersih ≈ 0) → verifikasi baca-balik di katalog pihak ketiga (filter `payTo=`).
Uji `ok:true` saja tidak cukup: bentuk balasan bisa sah tapi isinya salah (lihat jebakan 6).
