# Eksekusi, gerbang untung, dan batas

## Rumus wajib
```
profit = value_diekstrak − premium_flashloan − fee_swap − gas − bribe
```
Kirim hanya bila `profit > 3 × (premium + fee_swap + gas + bribe)`.

## Checklist sebelum gas keluar
- PoC lulus di fork **blok terbaru** DAN di satu blok lain.
- Profit > 3× biaya (jangan percaya "kelihatannya untung").
- `msg.sender.code.length` tidak dipakai sebagai guard di target.
- Token non-standar (fee-on-transfer, rebasing, blacklist) sudah diakomodasi.
- Tidak ada `whenNotPaused` / `nonReentrant` / cooldown yang menghalangi.
- Simulasi Tenderly sukses dengan state persis.
- EOA attacker bersih (tidak ada tx pending), attacker = CONTRACT (bukan EOA).
- `minOut` dari simulasi, bukan 0.

## Sumber flash loan (Base + mainnet)
- Balancer V2 Vault `0xBA12222222228d8Ba445958a75a0704d566BF2C8` — fee 0, likuiditas besar (terbukti terpakai di lab kita).
- Uniswap V3 — fee 0 (per pool), Aave V3 — 0,05% (terbukti di `liq-aave`).
- Cek dulu apakah target menolak kontrak (`require(msg.sender == tx.origin)` / `code.length == 0`).

## Kirim tx
- RPC privat: `https://rpc.flashbots.net` (mainnet) atau bundle `eth_sendBundle` + tip coinbase.
- Verifikasi setelah kirim: **saldo token naik terukur**, bukan status 1.

## Batas yang tidak dilanggar
- **Dana pihak lain tidak diambil.** Untuk target ber-program: PoC dikirim sebagai laporan (Immunefi dkk). Kelas yang SAH dieksekusi sendiri hanya yang desainnya membayar pemanggil: bonus likuidasi, keeper tip, arb/likuidasi pasar.
- Setiap biaya uji dicatat sebagai **BIAYA**, bukan pendapatan.
- Kredensial/kunci tidak pernah masuk chat; fork test tidak butuh kunci.
