# Selidik pembeli on-chain (data publik) — cara yang LOLOS

Tujuan: jawab "siapa beli $X di CA Y pada N menit lalu" pakai aliran dana on-chain, BUKAN label situs.

## 1. Ambil sig-nya
- DexScreener `/latest/dex/tokens/<MINT>` → pool; GT `/networks/solana/pools/<POOL>/trades` → daftar sig + nominal (hati-hati, lihat #4).
- Pool koin baru = sering ribuan tx/jam → **fokuskan jendela waktu saja**, jangan telusuri semua sig.

## 2. getTransaction — jebakan versi tx
```python
r = httpx.post(RPC, json={"jsonrpc":"2.0","id":1,"method":"getTransaction",
     "params":[sig, {"encoding":"jsonParsed", "maxSupportedTransactionVersion": 1}]})
```
`maxSupportedTransactionVersion: 0` bikin tx **versi 1** ditolak (error `-32015`) — gejalanya KELIHATAN seperti RPC throttle ("semua sig gagal"), padahal bukan. Selalu 1.

## 3. Siapa pembeli aslinya (bukan cuma signer)
- Hitung `deltaSOL = (postBalances[i]-preBalances[i])/1e9` per `accountKeys[i]`.
- SOL pembeli keluar dari **WSOL ATA** (akun non-signer!). Pembeli asli = `owner` dari ATA itu (dari `pre/postTokenBalances[].owner` untuk mint WSOL) — bukan signer.
- Token masuk ke ATA milik wallet lain lagi → catat sebagai **penerima token**.
- **Co-signer dengan delta SOL/token ~0 (cuma fee) = operator/router, BUKAN pembeli.** Contoh nyata: `AgmLJBMD…` selalu jadi co-signer di tx pool Meteora DBC, tapi pembelinya wallet lain yang berbeda tiap tx.
- Rumus arah pakai vault: **vault token turun = BUY**, vault token naik = SELL (paling tahan banting).

## 4. Label GeckoTerminal bisa KEKALIK
Di sebagian pool (contoh pool Raydium `uK2i6HFT…`) GT menulis "sell" untuk tx yang on-chain jelas BUY (token keluar dari vault) dan sebaliknya. **Jangan kirim verdict dari label GT** — verifikasi ke rantai dulu, baru lapor.

## 5. Profil wallet (yang bikin laporan bergigi)
- Umur: `getSignaturesForAddress` (balik dari TERBARU) — kalau jumlah balik == limit, umur TIDAK diketahui (jangan tulis 0,0 jam).
- Saldo, jumlah tx, jumlah token dipegang, sisa koin ini (0 = flipper).
- **Pendana (funding source)**: wallet-wallet yang lahir berdekatan / didanai alamat sama = satu operator (kelompok/bundle). Ini temuan paling kuat.
- RPC gratis yang jalan: `solana-rpc.publicnode.com`, `api.mainnet-beta.solana.com`. Jeda ~1-1,5 s antar panggilan; panggilan beruntun cepat = ditolak.

## 6. Batas yang TIDAK dilanggar
- Analisis **data publik on-chain** (alamat, aliran dana, keterkaitan) = boleh.
- **Deanonymisasi identitas dunia-nyata** pemilik wallet pihak lain (akun sosial/privat, bikin akun palsu buat ngintip profil orang) = **TOLAK**. Identitas nyata tidak ada di blockchain; jangan janjikan bisa ditarik.

## 7. Tool yang sudah ada
- `tools/selidik_pembeli.py <MINT> [usd_target] [menit]` — selidik + klaster/bundle.
- `tools/selidik_beli.py <MINT> <USD_TARGET> [MENIT_LAKU] [TOLERANSI_PCT]` — per jendela waktu.
