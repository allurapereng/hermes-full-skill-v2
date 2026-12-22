# DIAGNOSA "TOKEN BELI TAPI GAK BISA DIJUAL"

Dua keluarga penyebab, dan urutan ceknya beda per chain:

- **Solana (pump.fun / LaunchLab):** hampir selalu MASALAH LIKUIDITAS atau extension Token-2022. Lihat bagian Solana di bawah.
- **EVM / launchpad dengan venue relayer (Pons V2, pad gaya Uniswap V4):** kontrak token bisa 100% bersih dan tetap tidak bisa dijual — gerbangnya di VENUE (whitelist operator + intent bertanda tangan + fee/hook pool). Lihat bagian EVM / Uniswap V4.

---

# BAGIAN EVM / Uniswap V4 (pad + relayer)

Resep panjang (perintah, decoder, urutan bukti) ada di skill `onchain-contract-verification` →
`references/unsellable-token-forensics.md`. Aturan ringkas untuk kasus operator ini:

1. **Kontrak bersih ≠ bisa dijual.** `eth_call` `transfer()` DARI pemegang nyata (tanpa tanda tangan,
tanpa gas) yang lolos cuma membuktikan ERC20-nya bukan honeypot. Jangan berhenti di situ dan jangan
bilang "aman, tinggal jual" — gate-nya di pasar.
2. **Sensur penjual: siapa yang benar-benar menjual.** `eth_getLogs` pada token dengan topic2 = alamat
market, lalu baca `from` tiap tx dan hitung pemanggil UNIK. Belasan pemanggil melakukan ratusan jual
dalam menit = armada RELAYER/operator, bukan user.
3. **Gate pemanggil.** Panggil `isWhitelisted(address)` (`0x3af32abf`) pada market untuk: wallet user,
router app, vault app, relayer yang sudah terbukti, router DEX. `true` untuk relayer + `false` untuk
user = venue relayer-only. Decode revert `0x08c379a0` — teks seperti `Caller is not an operator` itu
bukti paling kuat, kutip apa adanya.
4. **Cek wallet user sendiri.** `eth_getCode`: 0 byte = EOA; 23 byte berawalan `0xef0100` = smart account
EIP-7702 (20 byte sisanya = alamat delegate). Plus `eth_getBalance` = 0 → user TIDAK bisa bayar gas,
jadi mustahil submit sendiri; semua harus lewat relayer venue. Sampaikan ini apa adanya.
5. **Fee/hook pool = "price impact" raksasa.** Enumerasi pool V4 dari log PoolManager (topic2/topic3 =
token); payload `Initialize` memuat `(fee, tickSpacing, hooks, sqrtPriceX96, tick)`. Fee puluhan persen
(20%, 70%, 88%) atau `hooks` NON-ZERO berarti pool memajaki; UI melaporkan "price impact 95%" = pajak +
dangkanan tipis, artinya harga yang ditampilkan TIDAK bisa direalisasi.
6. **Jangan menilai harga/depth dari saldo PoolManager V4** — itu singleton yang memegang SEMUA pool di
chain; angka dari situ akan mengarang harga.
7. **Alignment calldata wajib:** buang 4 byte selector dulu (`tx.input[10:]`) sebelum memotong 32 byte,
kalau tidak semua word bergeser dan decode-nya sampah. Ambil pool key dari tx jual SUKSES yang nyata,
jangan brute-force `keccak(poolKey)`. Ekor 65-byte tanda tangan (`0x41` + r/s/v `0x1b`/`0x1c`) = bukti
swap ditandatangani user tapi DIKIRIM relayer.

## Yang dilaporkan ke operator (EVM)

- Bisa dijual atau tidak, dan lewat JALUR MANA (wallet sendiri vs relayer venue).
- Nilai tampilan (USD/mcap) itu **harga kertas** kalau jalurnya terpajak/tergerbang — sebutkan angka
realistisnya sebagai ESTIMASI, bukan janji.
- Langkah yang ditawarkan (belum tervalidasi ujung-ke-ujung, sebut statusnya): naikkan setelan max price
  impact/slippage app ke 100% lalu Retry · coba jual SEPOTONG KECIL dulu dan lihat hasil nyatanya ·
  jangan tambah modal · kalau mentok, satu-satunya pintu = support venue (dompet relayer mereka).
- Jangan pernah minta private key/seed untuk "menjualkan".

---

# BAGIAN SOLANA

## 1. Kunci di sisi TOKEN (mint account)
`getAccountInfo(mint, encoding=base64)` → lihat `owner` program:
- `Tokenkeg…` = SPL klasik (paling aman, tidak bisa dikunci)
- `TokenzQd…` = Token-2022 → WAJIB parse TLV di offset 166 (`accountType` di 165)

Baca authority: `mintAuthority` (offset 4), `supply` (36), `decimals` (44),
`freezeAuthority` (50). Kalau freezeAuthority **None** → mustahil token dibekukan.

Extension Token-2022 yang bikin gak bisa jual: `NonTransferable` (9), `PermanentDelegate` (12),
`TransferHook` (14) yang programnya nolak, `DefaultAccountState` (6) = FROZEN,
`TransferFeeConfig` (1) dengan basis poin besar.

## 2. Kunci di sisi PASAR (penyebab nomor satu)
Ini penyebab tersering: **likuiditas pool dikuras**, bukan token dikunci.
- DexScreener: `liquidity.usd`, `txns.h24.buys` vs `sells`, `pairCreatedAt`.
  **Rasio beli/jual ekstrem (mis. 2664 beli : 2 jual) = volume beli palsu bot dev.**
- On-chain: `getMultipleAccounts([pairAddress])` → lamports = SOL nyata di pool.
  Pool berisi 0,002–0,006 SOL = kosong (cuma rent).
- **Uji kedalaman jual (paling menentukan)**: tangga quote Jupiter
  (`lite-api.jup.ag/swap/v1/quote`, kalau 429 → `api.jup.ag/swap/v1` dengan jeda 2-3s)
  untuk 100rb → 1jt → 10jt → seluruh supply. Kalau output **mentok sama**
  (~0,0002 SOL) dengan `priceImpactPct` 0,999 → pool kosong total. Harga DexScreener
  (mis. $0,0001) menyesatkan; harga jual riil bisa ~$0.
- Riwayat pool: `getSignaturesForAddress(pool)` → cari `err` seperti
  `{'InstructionError': [n, {'Custom': 100}]}` = gagal karena likuiditas/slippage.

## 3. Yang BISA "diakali" (jujur, terbatas)
- **Naikkan slippage** (30–50%) di Phantom/Jupiter → transaksi jual berhasil menerima
  sisa receh (kasus nyata: seluruh supply = 0,000214 SOL ≈ Rp 3). Ini satu-satunya akal.
- Kalau pool benar-benar kosong → **tidak ada** jalan lain; jangan janji bisa.
- **PENIPUAN umum**: jasa "unlock token stuck" / bayar gas dulu supaya bisa jual → tolak.

## 4. Yang JANGAN dilakukan
- Jangan minta/terima private key untuk "menjualkan" — suruh user jual sendiri dari wallet.
- Jangan sarankan beli lagi untuk "averaging down" koin yang poolnya kosong.
- Jangan bilang "token dikunci" sebelum cek freezeAuthority + extension: kalau itu None,
  klaim itu salah dan gampang dibantah bukti.

## Pelajaran
- Keluhan "gak bisa jual" hampir selalu **masalah likuiditas**, bukan masalah izin token.
  Cek pasar dulu (langkah 2) sebelum ngoprek mint account.
- Bukti terkuat yang gampang dicerna operator: **tangga quote Jupiter** + **lamports pool**
  + **rasio beli/jual**. Sajikan angkanya, bukan teori.
