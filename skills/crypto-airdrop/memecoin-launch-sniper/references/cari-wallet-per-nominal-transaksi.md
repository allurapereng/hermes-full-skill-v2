# Cari wallet berdasarkan NOMINAL transaksi (bukan "pelaku koin")

Operator biasanya minta: **"siapa wallet yang transaksi $X di CA Y pada N menit lalu"**.
Artinya bukan analisis naratif pelaku/creator/swarm — yang diminta **daftar wallet yang transaksinya
nominalnya mendekati angka yang dia sebut, di jendela waktu itu**. Kalau diberi cerita panjang soal
creator/bundle/operator, itu dianggap "analisamu kejauhan".

## Alur (tool: `tools/cari_nominal.py <CA> <USD> [MENIT] [TOLERANSI_PCT]`)

1. **DexScreener** `/latest/dex/tokens/<CA>` → daftar SEMUA pair + harga + likuiditas + tanggal pool.
   Satu mint bisa punya banyak pool (pumpfun, pumpswap, meteora, bonding curve). Jangan cuma ambil satu.
2. **GeckoTerminal** `/networks/solana/pools/<pool>/trades?trade_volume_in_usd_greater_than=1`
   → trade + `tx_hash` + `tx_from_address` + `volume_in_usd`. Filter jendela waktu + nominal ±toleransi.
3. **Verifikasi rantai** `getTransaction` → wallet **penerima token (owner ATA yang dapat token)** dan
   **sumber SOL**: akun ber-lamport-minus yang berupa token account WSOL (owner-nya = wallet yang bayar).

## Pelajaran penting

- **`tx_from_address` dari situs = penandatangan, BUKAN selalu pembeli.** Sering yang muncul adalah
  co-signer/router (contoh nyata: `AgmLJBMD…` = bot co-signer dengan delta 0). Pembeli sebenarnya =
  owner ATA yang menerima token; pembayarnya = owner ATA WSOL yang lamportnya berkurang.
- **Bisa 1 beli dibiayai BEBERAPA wallet** (bundle): contoh nyata 18,29 SOL ($1.990) dibayar
  `8ekCy2jHHUbW2ye…` ($1.623) + `AwtZZUJsRGLje9c5wE9q7zMNjA9ZkEuxTk8awBza14kr` ($365), token masuk
  ke wallet ketiga `FRT8YuLJ…`. Selalu cek owner tiap akun WSOL yang berkurang.
- **Label `kind` (buy/sell) GeckoTerminal bisa KEBALIK** di sebagian pool. Patokan benar: arah token
  vault — vault **keluar** token + user dapat token = BUY; vault **terima** token = SELL.
- **`getTransaction` wajib `maxSupportedTransactionVersion: 1`** untuk tx versi-1, kalau tidak RPC balas
  error dan script kelihatan "gagal" padahal cuma salah versi.
- GT sering **429/kosong** kalau dipanggil beruntun → retry 3x jeda 2-3 s, atau pakai DexScreener dulu.
- **Harga yang dikutip operator bisa tidak persis** (mis. ditulis `0.043696` padahal `0.000043696`, atau
  harga beberapa menit setelah beli). Cocokkan pakai nominal USD + jendela waktu, bukan harga saja.
- Jangan mengarang kalau tidak ada CA: tanpa CA/simbol tidak ada cara menemukan koinnya — minta CA-nya,
  dan siapkan toolnya supaya sekali kirim langsung jalan.
