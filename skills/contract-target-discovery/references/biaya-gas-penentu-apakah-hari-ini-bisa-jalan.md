## Biaya gas (penentu apakah hari ini bisa jalan)

- **Token ≠ gas.** Wallet berisi USDC tidak bisa mengirim transaksi apa pun tanpa native ETH; cek `cast balance` **sebelum** menyiapkan tembakan, dan jangan pernah bilang "cukup dana" hanya karena ada stablecoin.
- Ukur biayanya, jangan menebak: `cast gas-price --rpc-url <rpc>`; kalikan dengan gas approve (~73k) + swap (~220k). Di Base 14 gwei = 0,0000031 ETH per pasang approve+swap — cukup 0,00005 ETH untuk belasan percobaan.
- Jalan "gasless" yang nyata di Base: **Bebop PMM** `https://api.bebop.xyz/pmm/base/v3/quote?...` balas `gasFee.native = "0"` (maker bayar gas) **tapi ordernya tetap transaksi** → tetap butuh gas. Relay (`api.relay.link/quote`, swap same-chain Base) juga melangkah dengan tx `approve`. UniswapX/`api.uniswap.org/v2/quote` balas 500 tanpa api-key, `interface.gateway.uniswap.org` tidak resolve dari VPS.
- Pola pulih: skrip satu-perintah `approve` → `exactInputSingle` → `cast receipt` → cetak sisa gas/USDC, dengan gerbang `if saldo < 0,000002 ETH: berhenti + pesan jelas`. Jangan biarkan skrip mengirim approve saat gas hanya 1 wei — `gas required exceeds allowance (0)`.
- Nilai tukar pembanding dari quote resmi (1 USDC ≈ 0,0007 ETH di Base) dipakai untuk menilai apakah hasil swap masuk akal.
- **Kunci wallet kerja EVM** bisa dibuka sendiri walau hanya tersimpan tersandi: `/root/.taskmarket/keystore.json` → `POST {keyServerUrl}/api/devices/{deviceId}/key` body `{deviceId, apiToken}` → `deviceEncryptionKey` (32 byte hex) → AES-256-GCM atas `encryptedKey` (iv 12 byte, tag 16 byte). Simpan hasilnya 0600 (`/root/.secrets/tm-wallet.key`) dan **cocokkan `cast wallet address` dengan alamat yang diharapkan** sebelum dipakai.

### Mendanai gas dari rantai lain

- **Fee Solana hanya bisa dibayar SOL.** USDC SPL tidak bisa jadi fee payer: transaksi tersusun benar tetap gugur di simulasi dengan `InvalidAccountForFee` ("This account may not be used to pay transaction fees"). Jangan bilang "dana cukup" hanya karena ada USDC di dompet Solana.
- Cek native di **SEMUA** rantai sebelum berjanji mengeksekusi; dompet bisa berisi stablecoin di satu rantai dan 0 native di semua rantai lain.
- Jalur bridge yang terbukti tersusun (Relay, `POST https://api.relay.link/quote`, `originChainId: 792703809` untuk Solana, `destinationChainId` EVM): satu instruksi `deposit`, wallet kita satu-satunya penanda tangan. Pakai `scripts/sol_ke_eth.py`; ia **simulasi dulu** dan berhenti pada galat pertama.
- **Mengirim nilai ke alamat deposit Relay wajib menyertakan `data` langkahnya** (`cast send <to> --value <v> --data <data>`). Tx tanpa `data` dieksekusi `status 0` berkali-kali tanpa pesan yang menjelaskan; ambil `data` dari `steps[0].items[0].data` pada quote, dan quote ulang bila sudah kedaluwarsa.

> lanjut: `references/biaya-gas-penentu-apakah-hari-ini-bisa-j-2.md`
