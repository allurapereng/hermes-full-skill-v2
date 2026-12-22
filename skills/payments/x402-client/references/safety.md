# Pagar keamanan x402-client

- Burner, bukan dompet utama. Isi maksimal sekitar anggaran mingguan.
- `HERMES_X402_ALLOWED_HOSTS` default hanya `data-bot.my.id,api.data-bot.my.id`; menambah host = keputusan sadar.
- `HERMES_X402_MAINNET=0` memaksa flag `--allow-mainnet` untuk Base mainnet.
- Cap: `HERMES_X402_MAX_USD_PER_CALL` (default $0,05) dan `HERMES_X402_MAX_USD_PER_DAY` ($1,00).
  Harga di atas cap = berhenti, laporkan angka persis ke user.
- Receipt cache TTL 10 menit per (method,url,body) — mencegah bayar ganda saat retry.
- Harga 0 / kosong / payTo bukan alamat EVM valid → tolak.
- `settlement_pending`: simpan tx, cek on-chain, jangan bayar ulang.
- Jangan menaruh private key di repo/log/chat. `wallet.json` mode 600; kunci sumber boleh di `/root/.secrets/`.
- Setiap pembayaran tercatat di `~/.hermes/x402/spend.db` (host, url, atomic, usd, tx) — tanpa ledger, sengketa tak bisa ditelusuri.
- Endpoint yang mengganti `payTo` antar request = sinyal mencurigakan; laporkan.
- Uji dulu: `probe` (dry) selalu gratis; baru `fetch`.
