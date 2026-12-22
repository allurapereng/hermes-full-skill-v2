# Kelas cacat yang bisa dieksploit tanpa modal

| Kelas | Mekanisme | Contoh nyata | Alat uji kita |
|---|---|---|---|
| Oracle spot manipulation | geser harga di pool tipis → pinjam/mint berlebih di protokol yang baca `getReserves()` | Cream, Rari, Mango | POC1 di `poc-dasar.md` |
| Read-only reentrancy | baca harga pool saat state belum konsisten (callback/hook) | Curve/Vyper 2023, Balancer 2023 | harness fork + callback palsu |
| Reentrancy klasik / CEI | external call sebelum update saldo | Euler 2023 | forge + `--fork-block-number` |
| Accounting fee-on-transfer | deposit token ber-fee → saldo internal > saldo nyata | fork Compound | bandingkan `balanceOf` vs catatan internal |
| First-depositor inflation | donasi ke vault → korban dapat 0 share | vault ERC-4626 lama | POC2 |
| Proxy belum di-init | `initialize()` siapa pun bisa klaim | deployment baru | `owner()==0x0` + TX (bukan eth_call) |
| validateUserOp tanpa cek tanda tangan | jalankan UserOp dari akun 4337 siapa pun | audit 4337 | panggil `validateUserOp` dari EOA acak |
| Replay signature / permit tanpa nonce | ulang tanda tangan | Permit2, ERC-2612 salah | panggil dua kali dengan payload sama |
| ecrecover tanpa cek address(0) | signer kosong lolos | klasik | signature `v=27,r=0,s=0` |
| Governance flash loan | pinjam token gov, vote, repay | Beanstalk 2022 | cek `block.number` snapshot vs delay |
| **Bukan bug, tapi untung** | arb antar-pool, likuidasi | jalan tiap hari | `flash-loan-profit-engine`, `liq-aave` |

Catatan lapangan kita: di Base (Des 2026) arbitrase 2-hop nyata **negatif** (fee+impact > gap) dan likuidasi Aave berbonus **5,4–5,82%** tetapi jarang ada posisi HF<1 yang layak. Jadi urutan: cacat kontrak dulu, mekanisme pasar kedua.
