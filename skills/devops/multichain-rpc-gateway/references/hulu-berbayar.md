# Hulu berbayar sebagai cadangan (Tatum, QuickNode)

Kebijakan pemilik: **gratis dulu, berbayar hanya kalau seluruh hulu gratis gagal**. Hulu berbayar ditaruh di ekor
`hulu.json` dengan `kelas: "bayar"`; server selalu mengurutkan `gratis` di depan tanpa peduli urutan berkas.

## Tatum (header `x-api-key`)

Base URL: `https://<rantai>-mainnet.gateway.tatum.io`, JSON-RPC POST ke `/`. Nama host yang TERBUKTI menjawab:

| rantai | host |
|---|---|
| base | `base-mainnet.gateway.tatum.io` |
| ethereum | `ethereum-mainnet.gateway.tatum.io` |
| arbitrum | `arbitrum-one-mainnet.gateway.tatum.io` (bukan `arbitrum-mainnet` → 404) |
| optimism | `optimism-mainnet.gateway.tatum.io` |
| polygon | `polygon-mainnet.gateway.tatum.io` |
| bsc | `bsc-mainnet.gateway.tatum.io` |
| avalanche | `avalanche-mainnet.gateway.tatum.io` |
| solana | `solana-mainnet.gateway.tatum.io` (metode Solana, bukan `eth_*`) |

Tatum **tidak punya** linea/scroll/mantle/zksync — empat rantai itu hanya gratis; kalau semua hulu gratisnya mati,
panggilan gagal dengan "semua hulu gagal" dan itu jawaban yang benar (jangan mengarang hulu).

## QuickNode (token DI JALUR URL)

`https://<nama>.quiknode.pro/<token>/` — tanpa token di jalur, endpoint tampak mati (401/000). Simpan URL lengkap
(termasuk token) di env pemilik (`/root/solscan/.env` → `QN_SOL_URL`), jangan pernah mencetaknya ke log/laporan.

## Menyusun & menguji

- Penyusun `build_hulu.py` membaca kunci (`/root/.secrets/tatum.key`, env QuickNode) lalu menulis `hulu.json`;
  kunci tidak pernah masuk ke berkas konfigurasi yang di-commit atau ke chat.
- Uji jalur berbayar tanpa menyentuh produksi: `RPC_PAKSA_BAYAR=1 RPC_PORT=8589 python3 server.py`
  (hanya hulu `kelas: bayar`). Matikan instance uji lewat PID eksplisit.
- Respons produksi memuat header `X-Hulu`; pakai itu untuk membuktikan hulu mana yang melayani, bukan menebak dari log.

## Angka pembanding (terukur dari VPS ini)

```
gratis base getBalance p50 32,4 ms   ·  Tatum p50 56,0 ms
failover ke gratis #3 p50 94,7 ms    ·  failover ke Tatum p50 58,8 ms
```
Berbayar bisa lebih cepat daripada salah satu hulu gratis, tapi tetap cadangan: prioritas ditentukan kebijakan,
bukan latensi satu kali ukur.
