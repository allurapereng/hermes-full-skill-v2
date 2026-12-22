# Log dan topik

- topic0 = tanda tangan event. Transfer: `0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef`.
- topic1 = `from` (32 byte, alamat di 40 hex terakhir). topic2 = `to`, bila event memakai dua alamat terindeks.
- `data` pada Transfer = jumlah (uint256); pada token berdesimal perlu dibagi 10**decimals.
- Approval: topic0 `0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925`.
- Swap V2: topic0 `0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822` — pembayar sesungguhnya sering muncul di topic1/2, bukan `tx.from`.
- Native transfer tidak memakai log; baca `value` pada tx/receipt.
