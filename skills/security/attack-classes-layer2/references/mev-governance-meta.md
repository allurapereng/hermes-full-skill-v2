# MEV/timing, governance, meta-skill, dan alat

## MEV & timing
- **Sandwich dengan flash loan**: pinjam dalam bundle, beli sebelum korban, jual sesudah, bayar loan.
- **Backrun arbitrase**: dua pool beda harga, satu tx yang menggeser; nol modal dengan flash loan dalam satu bundle.
- **JIT liquidity V3**: mint posisi sempit di sekitar harga, biarkan swap korban membayar fee, burn, ambil fee — modal besar tapi kembali di blok yang sama.
- **Mempool sniffing tx admin**: `setFee(100%)`, `setOracle`, `pause`, `upgrade`, `renounceOwnership` bisa di-front-run.
- **MEV-Share/MEV-Blocker**: daftarkan bundle, ambil sebagian backrun value.
- Alat: `eth_sendBundle`, `eth_callBundle`, `eth_subscribe("newPendingTransactions")`, `coinbaseDiff`.

## Governance
- **Voting delay 0 + quorum rendah**: flash loan token gov → propose → vote → queue → execute dalam satu tx kalau tanpa timelock.
- **Snapshot block vs block vote**: kalau snapshot di blok proposal (bukan `block.number-1`), pindahkan token setelah propose.
- **Proposal berisi delegatecall**: satu proposal bisa menjalankan apa pun di treasury — cek `execute` memvalidasi target.
- **Timelock eta lemah**: tanpa cek `block.timestamp >= eta`, timelock jadi dekorasi.

## Meta-skill yang membedakan
- **Decompile**: `heimdall decompile --rpc-url $RPC $TARGET -o out/`, `cast disassemble $(cast code $TARGET)`.
- **Diff fork vs upstream** (paling produktif untuk TVL menengah): clone upstream, ambil source target, `diff -u`; tiap perbedaan = kandidat.
- **Symbolic execution**: `halmos --function testExploit --solver-timeout 60000` (terpasang di VPS kita).
- **Fuzzing invariant**: Echidna/Medusa dengan invariant eksplisit (`sum(balance)==totalSupply`, `totalDebt<=totalAssets`, sharePrice monoton) — cari urutan panggilan yang memecahkan invariant.
- **Statis terarah**: `slither $T --detect reentrancy-eth,arbitrary-send-erc20,uninitialized-state,divide-before-multiply`.
- **Recon pasif**: DefiLlama TVL, `cast logs --address` untuk event `Initialized`/`Upgraded`, GitHub commit terbaru yang belum di-deploy.
- **Gas golfing**: `forge snapshot --diff`.
- **Laporan**: ringkasan, dampak, aktor, precondition, langkah repro, PoC, fix.

## Alat kita yang sudah ada
- `scripts/detect_kelas.py` (skill ini) — pemeriksa kelas A/B otomatis, read-only.
- `/root/ladang-dana/lab-zero` — forge + forge-std, `via_ir=true`, template PoC teruji.
- forge/cast/anvil, slither, halmos, echidna, medusa, z3 — semua terpasang di `/root/.foundry/bin` + `/usr/local/bin`.
