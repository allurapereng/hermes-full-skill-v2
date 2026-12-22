# 4c. Membuktikan fork pada chain replay TANPA akun, tanpa EVM RPC

## 4c. Membuktikan fork pada chain replay TANPA akun, tanpa EVM RPC

Node replay berjalan tanpa key dan tanpa dana, jadi `cast call`/`cast code` dan deploy kontrak
bukan jalan. Dua bukti yang bisa dipanen read-only:

1. **Milestone header** — field yang hanya ada setelah fork. Untuk VeChainThor: `baseFeePerGas`
   (`0x9184e72a000` = `InitialBaseFee` 1e13), bukan `baseFee`. Bandingkan blok `fork-1` vs `fork+1`.
2. **State kontrak builtin lewat REST node** (`/accounts/<addr>` → `{balance, energy, hasCode}`,
   `/accounts/<addr>/code` → bytecode hex). Alamat kontrak builtin = nama ASCII di-pad ke 20 byte:

```bash
addr(){ python3 -c "h='$1'.encode().hex();print('0x'+'0'*(40-len(h))+h)"; }
curl -s $API/accounts/$(addr Staker)    # balance = stake terkunci; hasCode=true = kontrak hidup
curl -s $API/accounts/$(addr Energy)    # energy = VTHO yang dipegang kontrak
curl -s $API/accounts/$(addr Params)/code | head -c 120
```

Stake yang hanya bisa masuk setelah transisi PoA→PoS (mis. ratusan juta VET di kontrak `Staker`)
adalah bukti keras bahwa fork transisi benar-benar dieksekusi, bukan hanya bloknya lewat. Lengkapi
dengan `com: true` + `isFinalized: true` dan **signer yang berganti antar blok** (multi-validator,
bukan single-signer PoA).

Untuk memantau fork yang belum tercapai, jangan tunggu di foreground: jalankan
`scripts/verify_fork_transition.py` di bawah PM2 — ia membandingkan 3 blok pra-fork vs 4 blok
pasca-fork (`size`, `gas` per tx, `baseFeePerGas`, `com`, `isFinalized`), menulis markdown, dan
keluar dengan kode 2 bila ada pelanggaran.

