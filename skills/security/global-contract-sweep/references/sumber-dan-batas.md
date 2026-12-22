# Sumber penemuan lain (untuk menambah cakupan)

- **Tx deploy**: `eth_getBlockByNumber` per blok → `to == null` (butuh RPC arsip untuk blok lama; jangan untuk semua rantai sekaligus).
- **Factory events**: PoolCreated UniV3 `0x783cca1c…`, PairCreated V2 `0x0d3648bd…`, Aerodrome/Slipstream — hasilkan pool baru yang sering memegang dana.
- **Explorer API**: Routescan (`api.routescan.io/v2/network/mainnet/evm/<id>/etherscan/api?module=contract&action=getsourcecode`) untuk kontrak terverifikasi; Blockscout per instance (banyak diblok Cloudflare).
- **DefiLlama adapters**: repo `DefiLlama/DefiLlama-Adapters` memuat alamat protokol per rantai (bukti TVL).
- **Daftar rantai**: `chainlist.org/rpcs.json` (chainId) — dipakai `rpc_pool.py`.

## Batas yang nyata
- Sourcify hanya kontrak terverifikasi (~kecil dari populasi). Untuk kontrak tanpa source, kelas bytecode (K3/K5/K9) tetap jalan.
- RPC publik membatasi `eth_getLogs`; kueri jendela kecil (≤2.000 blok).
- Rantai L2 murah = paling produktif untuk sapuan cepat; mainnet Ethereum lambat per blok.
- Jangan menyapu Solana dengan alat ini (butuh RPC & program account berbeda).
