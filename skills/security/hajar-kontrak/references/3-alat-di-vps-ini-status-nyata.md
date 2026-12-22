## 3. Alat di VPS ini (status nyata)
Standar PoC yang lolos triase (kelas → invariant → bukti → PoC yang ditolak) ada di skill `contract-poc-gate`; generasi harness: `python3 ~/.hermes/skills/security/contract-poc-gate/scripts/poc_scaffold.py --list`.

Lihat `references/alat-dan-perintah.md`. Ringkas: forge/cast/anvil, slither, halmos, echidna, medusa, z3, solc **TERPASANG**; aderyn, mythril, semgrep, caracal, manticore, wake **TIDAK TERPASANG** (jangan diklaim dijalankan).
Untuk target Move/Sui: harness, cara cetak digest, signing off-chain, dan query on-chain ada di
`references/move-sui-poc.md`.

### Cek kompatibilitas alat sebelum menyimpulkan hasil sapuan
Slither mem-parse AST sendiri dan **crash** (`AssertionError` di `expression_to_slithir.py`) pada pragma yang belum dikenalnya (mis. `0.8.34`). Crash = **nol detektor jalan**, bukan "kontrak bersih". Wajib:
1. Setelah sapuan, cek bahwa alat benar-benar menghasilkan temuan/daftar detektor (`grep -c Detector`, exit code). Exit != 0 atau `AssertionError` → tulis "alat gagal pada pragma X", jangan pakai sebagai bukti.
2. Fallback yang selalu tersedia: `forge build --skip test --skip script` (bukti kompilasi nyata), lalu `forge test --summary` sebagai baseline, baru tambah harness PoC sendiri. Bila `lib/` kosong, isi submodule dulu.
3. Jangan pernah menulis "slither bersih" atau "hasil alat: 0" dari run yang gagal — itu pernyataan palsu yang akan dikutip sesi berikutnya.

