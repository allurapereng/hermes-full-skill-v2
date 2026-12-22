# Monitor koin untuk panel launcher (harga, volume, bonding, holder, alert)

Tujuan: memantau koin milik operator SENDIRI dan memberi notifikasi ambang.
Murni baca — tidak ada eksekusi beli/jual, tidak ada pembuatan volume.

## Sumber data (semua tanpa kunci API)

**Harga & volume — Dexscreener**

```
GET https://api.dexscreener.com/latest/dex/tokens/<mint>
→ pairs[]; pilih pair dengan liquidity.usd TERBESAR (bukan yang pertama)
   priceUsd · marketCap (fallback fdv) · volume.h1/h24 · liquidity.usd · txns.h1.buys/sells
```

Koin pump.fun yang belum graduate sering belum punya pair → balasan kosong atau field 0.
Itu "belum terindeks", bukan error; tampilkan `-`, jangan `0`.

**Bonding % — akun kurva on-chain**

```
PDA ["bonding-curve", mint] pada program 6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P
raw = base64(getAccountInfo)
8 byte discriminator, lalu 5×u64 little-endian:
  virtual_token_reserves · virtual_sol_reserves · real_token_reserves
  · real_sol_reserves · token_total_supply
byte ke-48 = complete (bool)
bonding% = real_sol_reserves / 1e9 / 85 * 100
```

Jebakan: koin yang sudah GRADUATE melaporkan `complete = true` dengan reserve 0, sehingga
bonding terbaca **0%**. Tampilkan 100% kalau `complete`, jangan 0 — operator membacanya
sebagai "kurva tidak jalan" dan menyimpulkan data panel rusak.

**Konsentrasi holder**

```
getTokenLargestAccounts(mint) → 20 akun terbesar
getTokenSupply(mint) → penyebut
top1% / top10% = jumlah uiAmount / supply
```

Ini 20 akun terbesar, BUKAN jumlah pemegang total. Jangan pernah memberi label "holders: N"
dari daftar itu.

## Alert

- Simpan snapshot terakhir per mint; gerak harga dihitung dari snapshot sebelumnya
  (bukan dari harga rilis) supaya angkanya konsisten antar putaran.
- **Cooldown per jenis alert** (mis. 1800 detik) disimpan per mint:
  `kirim: {bonding: ts, volume: ts, gerak: ts, top10: ts, mcap: ts}`.
  Tanpa ini, loop 90 detik membanjiri chat dan operator mematikannya.
- Jenis: bonding target · graduated (sekali) · volume 1 jam · gerak harga % · top10 % · mcap.
- Kirim `sendMessage` `parse_mode=HTML`, `disable_web_page_preview`. Escape tiap `<` mentah —
  satu `<` yang bukan tag sah membuat Telegram menolak SELURUH pesan.
- Simpan hasil kirim (`tg_ok: true/false`) di state koin. "Terkirim" harus bisa dibuktikan,
  bukan diasumsikan dari tidak adanya error.
- Token bot: baca dari env/berkas yang sudah ada (mis. `/root/.hermes/.env`), jangan membuat
  bot baru hanya untuk panel ini.

## Loop

- Thread daemon di proses panel, interval ≥30 detik (bawaan 90).
- Hanya jalan kalau daftar koin TIDAK kosong — kalau tidak, tiap instance menembak API tiap
  putaran tanpa guna dan menghabiskan kuota RPC/agregator.
- State di `data/monitor.json` mode 0600.

## Verifikasi tanpa menunggu pasar

1. Tambahkan mint pump.fun yang SUDAH graduate (mis. Fartcoin
   `9BB6NFEcjBCtnNLFko2FqVQBq8HHM13kCyYcdQbgpump`): harga/mcap/volume harus terisi dan
   bonding tampil 100, `selesai: true`.
2. Mint non-pump (mis. USDC `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`) WAJIB ditolak
   dengan "bukan koin pump.fun (akun kurva tidak ada)". Kalau diterima, validasi mint tidak jalan.
3. Turunkan ambang (volume 1 USD) lalu cek paksa: satu alert harus muncul dan `tg_ok: true`.
   Hapus koin uji sesudahnya supaya daftar operator bersih.

## Yang tidak dibangun di sini

Tidak ada order otomatis, tidak ada loop beli-jual. Monitor = mata, bukan tangan.
