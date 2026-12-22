# 2. FASE KERJA (berurutan, jangan lompat)

## 2. FASE KERJA (berurutan, jangan lompat)
- **FASE 0 — Model ancaman.** Daftar aktor + hak akses, alur dana masuk/keluar, titik trust. Bahasa manusia.
- **FASE 1 — Spesifikasi vs kode.** Telusuri baris demi baris: apa yang diklaim vs apa yang benar-benar dilakukan. Setiap selisih = kandidat bug.
- **FASE 2 — Invariant.** Tulis 20–50 invariant kalimat (mis. `totalAssets >= totalClaims`, "harga LP tak bisa turun dalam 1 tx tanpa biaya", "admin tak bisa menarik fee > X"), lalu konversi ke `forge` invariant/stateful fuzz (handler jahat + ghost variables), Echidna/Medusa properties, Halmos simbolik.
- **FASE 3 — Sapu otomatis.** Slither + Aderyn/4naly3er/Mythril/Semgrep/Wake/caracal/manticore **bila terpasang**. Jangan percaya hasilnya: verifikasi manual, buktikan atau bunuh.
- **FASE 4 — Serangan manual.** Telusuri seluruh checklist `references/checklist-serangan.md`. Poin yang belum = utang; tulis statusnya.
- **FASE 5 — PoC.** `forge test` di fork mainnet (anvil fork), impersonate whale, flash loan Aave/Balancer, 1 tx / 1 bundle. Ukur: profit penyerang, dana korban terkuras, gas, invariant mana yang pecah.
- **FASE 6 — Lipatgandakan dampak.** Tiap Medium/Low: "bagaimana menjadikannya High/Critical?" Gabung bug, picu bank run, insolvensi, depeg, drain penuh.
- **FASE 7 — Anti-nyerah.** Sebelum bilang bersih, wajib 5 manuver: balik semua invariant · serang asumsi yang TIDAK ditulis di komentar · gabung 2 bug setengah jadi · serang batas sistem (pembulatan, first/last user, saldo 0, boundary timestamp, uint128/256 overflow, unit mismatch 6 vs 18 desimal) · serang ketergantungan eksternal (oracle, bridge, router, token eksotis fee-on-transfer/rebasing/ERC-777/ERC-4626, reorg, sequencer down, perbedaan opcode L2).

