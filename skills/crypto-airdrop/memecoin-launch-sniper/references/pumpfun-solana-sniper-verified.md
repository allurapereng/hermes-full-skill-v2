# Sniper pump.fun Solana — yang SUDAH TERBUKTI (live, Okt 2026)

Semua di bawah ini diverifikasi langsung, bukan asumsi. Angka = hasil ukur nyata.

## 1. Telinga: deteksi token baru detik-0 tanpa API key

- WS **gratis**: `wss://api.mainnet-beta.solana.com` → `logsSubscribe`
  `{"mentions":["6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P"]}`, `commitment: "processed"`
  → 250-390 pesan/detik. `wss://solana-rpc.publicnode.com` **DIAM** (0 pesan), dRPC = paid only.
- Filter log `"Program log: Instruction: CreateV2"` → **48-68 token baru/menit**.
- **CA diambil DARI LOG**, nol RPC tambahan: cari baris `Program data: <base64>`,
  urai anchor: 8 byte discriminator **`1b72a94ddeeb6376`** lalu LE:
  `String name`, `String symbol`, `String uri`, `Pubkey mint`, `Pubkey bonding_curve`,
  `Pubkey user`, `Pubkey creator`. → **mint = fields32[0]**.
- Mint valid = owner `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb` (**Token-2022**),
  vanity sebagian berakhiran `pump`.
- **PITFALL**: `getAccountInfo` wajib `commitment: "processed"`. Kalau `"finalized"`,
  token umur <1 detik balas null → dikira bukan akun.
- `frontend-api-v3.pump.fun/coins/latest` & `coins/user-created-coins` = **404** (sudah pindah).

## 2. Eksekusi: pakai Jupiter, jangan rakit instruksi pump.fun manual

- `https://lite-api.jup.ag/swap/v1/quote` dan `/swap` — **publik, tanpa key**.
- Jupiter **sudah support bonding curve pump.fun** → `routePlan[].swapInfo.label == "Pump.fun"`.
  Terbukti quote token pump.fun umur beberapa jam jalan (BONK lewat Whirlpool, token pump lewat Pump.fun).
- Alur: `quote` → `POST /swap {quoteResponse, userPublicKey, wrapAndUnwrapSol:true,
  dynamicComputeUnitLimit:true}` → `swapTransaction` (base64) →
  `VersionedTransaction.from_bytes` → `VersionedTransaction(msg, [kp])` →
  `sendTransaction` `{encoding:base64, skipPreflight:true, preflightCommitment:"processed"}`.
  Tx nyata ≈ **1.213 byte** siap kirim.
- **PITFALL**: Jupiter `lite-api` gampang **429**. Kasih jeda ≥1-2s antar panggilan,
  cache harga 3s, dan retry backoff. Jangan gebrak beruntun.

## 3. Harga token detik-0 (Dexscreener belum mengindeks)

- Dexscreener butuh pool terindeks → token menit-0 **tidak ada**.
- Solusi: **harga dari Jupiter** — minta quote jual sebagian token (mis. 1/10 saldo),
  hitung `sol_per_raw = outAmount / amt / 1e9`. Ini harga **yang benar-benar bisa didapat**,
  bukan harga layar. Route Pump.fun juga memberi sinyal (bonding curve vs `Pump.fun Amm` = sudah migrasi).

## 4. Gerbang audit — nyelametin duit (WAJIB)

`GET https://lite-api.jup.ag/tokens/v2/search?query=<mint>` → array `[{...}]` berisi
`audit{mintAuthorityDisabled, freezeAuthorityDisabled, topHoldersPercentage}`,
`liquidity`, `mcap`, `holderCount`, `organicScore`, `isVerified`, `dev`, `createdAt`,
`stats5m/1h/6h/24h`.

- `freezeAuthorityDisabled == false` → **dev bisa BEKUKAN token = GAK BISA JUAL**. Tolak.
- `mintAuthorityDisabled == false` → dev cetak token tanpa batas. Tolak.
- `topHoldersPercentage > 60` → risiko dump. Tolak.

## 5. Gerbang umur: umur akun X & umur domain

- Umur akun X: `GET https://api.fxtwitter.com/<handle>` (gratis, tanpa key) →
  `user.joined` format **`%a %b %d %H:%M:%S %z %Y`**, plus `followers`/`tweets`.
- Umur domain: RDAP. **Jangan hardcode tabel registry per-TLD, dan jangan pakai `rdap.org`
  sebagai jalur utama.** Ambil bootstrap resmi IANA (`data.iana.org/rdap/dns.json` → peta
  TLD→base) lalu panggil registry **langsung**: `<base>domain/<d>`, ambil
  `events[eventAction~=regist].eventDate`. Tabel hardcode itu ranjau: `.fun` yang benar adalah
  `rdap.radix.host`, **bukan `rdap.nic.fun`** — salah entri bikin seluruh token `.fun` (TLD
  terbanyak di pump.fun) diam-diam jatuh ke jalur lambat dan mayoritas gagal gerbang. Rinciannya
  di `gate-data-sources.md` §2.
  **PITFALL**: curl tanpa `-L` balas kosong → pakai httpx `follow_redirects=True`.
- Domain "website" di metadata sering sampah/agregator: `coincommunities.org` (muncul 23x/134 token),
  `j7tracker.io`, `github.com` (umur 6938 hari → pasti gagal gate umur), `tiktok.com`, `facebook.com`.

## 6. Angka nyata hasil ukur (jangan tebak)

Ukur 250 token pump.fun dalam 5 menit (paralel 12, ~0,4s/token):

| Hasil | Jumlah | Catatan |
|---|---|---|
| Punya link X | 24,6% | |
| Punya website | 28,4% | |
| Punya X **dan** website | **15,7%** | syarat minimum G1+G2 |
| Polos (tanpa keduanya) | 62,7% | sampah |
| **LOLOS 5 gerbang** | **7 (2,8%)** | → ~84 kandidat/**JAM** = ~2.016/**HARI** |

Alasan skip teratas: `g1_x` (tanpa link X / umur tua), `g2_domain` (tanpa website/umur tua),
`g3_*_reuse`, `g0_meta`. Handle X sampah yang sering muncul: `@a1lon9` (pendiri pump.fun — impersonasi),
`@Pumpfun`, `@trackside_fun`.

**Konsekuensi duit (HITUNG DENGAN BENAR)**: laju masuk token = **50/menit = 72.000/hari**.
Lolos 2,8% → **~2.016 tembakan/hari** (bukan 84 — 84 itu per JAM). Setelah fix konkurensi
metadata, lolos naik ke **5,0% → ~2.880/hari**. Pada $20/tembakan = volume **$40.000-57.000/hari**,
fee 3,85% = **~$1.550-2.200/hari kebakar**.

**Kesimpulan arsitektur**: modal secuil (2 SOL ≈ $232) MUSTAHIL mengejar angka ini.
Bot WAJIB punya (1) **cap tembakan/hari**, (2) **antrean pilih-skor-tertinggi** (top-N),
bukan beli semua yang lolos gerbang. Gerbang = lantai keamanan, bukan penentu volume.
**Jangan pernah lapor 'per hari' dari sampel beberapa menit tanpa mengalikan laju masuk —
kesalahan 24x pernah terjadi (84/jam dilaporkan sebagai 84/hari).**

## 7. PITFALL PROSES (bikin salah baca hasil)

- **Python memuat modul saat proses start** — patch file di tengah proses panjang
  TIDAK berpengaruh. Ukur ulang dari proses BARU, kalau tidak hasilnya menyesatkan
  (nyata: 0% vs 2,8% — bedanya cuma kode basi).
- Metadata IPFS: 1 gateway tidak cukup. Rantai: `ipfs.io`, `dweb.link`, `nftstorage.link`,
  `gateway.pinata.cloud`, `cloudflare-ipfs.com`, `w3s.link`, `{cid}.ipfs.w3s.link`.
  Dengan 6 gateway → **40/40 berhasil** (tanpa → 51% gagal).
- **Metadata gagal ~50% kalau dipanggil 12 paralel** (gateway IPFS nge-rate-limit/timeout),
  padahal **sekuensial 40/40 (100%)**. Terbukti dari dua run: uji gerbang paralel 12 →
  `g0_meta` gagal 124/250; diagnosa sekuensial → 0 gagal. **Batasi konkurensi metadata
  ke ±4** (pisahkan dari paralelisme gerbang lain) + retry. Kalau tidak, gerbang
  menolak token yang sebenarnya layak → hit-rate terbaca lebih rendah dari aslinya.
- `asyncio.CancelledError` = **`BaseException`**, bukan `Exception` — `except Exception`
  tidak menangkapnya, error bocor keluar.
- Gate RPC/API saat ngadat jangan `fail-closed` mentah-mentah (bot jadi nol tembakan).
  Andalkan indeks lokal yang melihat SEMUA token baru real-time; jadikan on-chain `fail-open`.

## 8. Wallet Solana — derivasi Phantom, terbukti benar

- SLIP-0010 ed25519, path `m/44'/501'/<akun>'/0'`. **ed25519 hanya hardened** —
  segmen tanpa `'` langsung error.
- Implementasi: `I = HMAC-SHA512(b"ed25519 seed", seed)` → `key=I[:32], chain=I[32:]`;
  per segmen `HMAC-SHA512(chain, b"\x00"+key+ser32(idx|0x80000000))`.
- **LULUS vektor resmi SLIP-0010**: seed `000102030405060708090a0b0c0d0e0f` → privat
  `2b4be7f19ee27bbf30c667b642d5f4aa69fd169872f8fc3059c08ebae2eb19e7`.
- Export: Phantom = base58 dari `bytes(keypair)` (64 byte); Solflare = JSON array 64 angka.
- Uji: mnemonic `abandon x11 about` → address `HAgk14JpMQLgt6rVgv7cBQFJWFto5Dqxi472uT3DKpqk`.

## 9. Robinhood Chain (chainId 4663)

RPC `https://rpc.mainnet.chain.robinhood.com` / `https://robinhood-rpc.publicnode.com`.
Blockscout `https://robinhoodchain.blockscout.com`. Pons factory AKTIF
`0x7ED598bcef8bd9edd8c97a195c6d13f40801ec7e` (bonding curve); factory lama berhenti launch.
Uniswap V3 SwapRouter02 `0xCaf681a66D020601342297493863E78C959E5cb2`,
V2 `0x07E9002B1549bE8E5A4f94AD0c9CA586Cf7078a6`.

## 10. Runtime

`python3` default bisa terlalu baru (mis. 3.14) → banyak wheel tidak ada.
Pakai `/usr/bin/python3.10` + venv; `apt-get install python3.10-venv python3.10-dev` dulu.
Paket: `telethon python-dotenv requests httpx websockets web3 solders base58 qrcode mnemonic`.

## 11. Menambah launchpad KEDUA tanpa menyentuh logika harga lama

Masalahnya: seluruh pipeline (gerbang mcap, hijau/merah, laporan) sudah ditulis untuk BENTUK
kurva pump.fun, sementara launchpad lain memberi harga dalam USD. **Jangan tulis jalur harga
paralel** — bikin ADAPTOR yang menerjemahkan harga sumber baru ke bentuk kurva pump.fun, lalu
seluruh kode lama (gerbang, statistik, panel) jalan apa adanya tanpa satu pun `if sumber ==`.

- pump.fun: `harga = virtualSol / (virtualToken + 1)`-style dari akun bonding curve →
  `mcap = harga × 1e6 × hargaSOL` (supply 1e9, 6 desimal).
- Sumber berbasis USD (Raydium LaunchLab / StonkFun): `harga = usdPrice × 1000 / hargaSOL`,
  lalu masuk rumus mcap yang SAMA. Hasil terverifikasi: `usdPrice 3,5678e-6`, SOL $116 →
  mcap **$3.568** — konsisten dengan mcap awal kurva pump.fun (±$3,2rb), jadi ambang mcap yang
  sudah disetel operator tetap sahih lintas launchpad.
- Sumber harga USD: `https://api.jup.ag/price/v3` (fallback `https://lite-api.jup.ag`) →
  `usdPrice` + `liquidity` + penanda launchpad.
- Simpan **kategori sumber di setiap entri** (token lolos, gugur, tunggu-mcap, notifikasi, panel).
  Tanpa itu, operator tidak bisa menilai launchpad mana yang layak digarap.
- **Pitfall jalur kedua:** telinga sumber baru bisa tampak "senyap" padahal hidup, kalau log-nya
  cuma ditulis pada satu cabang (mis. hanya saat ditolak). Tulis **heartbeat berkala** yang memuat
  angka (koin baru / masuk scan / metadata OK / skip / error) plus log `[MASUK]` dan `[GUGUR] <alasan>`.
  Terbukti: setelah heartbeat dipasang, telinga yang dikira mati ternyata mengolah 2 koin/3,5 menit.
- **Metadata sumber non-pump.fun ada di rantai**, bukan di API: akun mint Token-2022 membawa
  ekstensi TokenMetadata berisi URI JSON. Urai dengan **bidang eksplisit lebih dulu** (`twitter`,
  `website`); jangan asal comot URL pertama — host penyimpanan (`gateway.irys.xyz`) dan nama
  launchpad sendiri (di `createdOn`/deskripsi) mudah salah kebaca sebagai website token.
