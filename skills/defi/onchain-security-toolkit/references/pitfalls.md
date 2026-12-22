# Pitfalls

## Pitfalls
- **Batch JSON-RPC bisa dijawab SEBAGIAN — jangan pernah membacanya sebagai “bersih”.** Penyedia sering menjawab
  `200` dengan error per item (rate-limit/revert) sehingga sebagian hasil `null`; keputusan kelas (owner, slot proxy,
  kode) lalu hilang tanpa jejak dan record tampak lolos. Wajib: isi ulang HANYA field yang kosong, satu permintaan per
  panggilan, bergilir ke 2–3 RPC lain; kalau tetap kosong tandai `rpc_gagal` dan JANGAN simpulkan aman. Deteksi cepat:
  hitung jumlah `null` dalam satu batch; `0 < null < len` = hasil tidak sah.
- **Jangan baca hasil per POSISI setelah menyunting daftar request.** Menyisipkan satu permintaan di tengah daftar
  menggeser semua indeks: pernah nilai slot `impl` (EIP-1967) dibaca sebagai hasil `initialize()` sehingga kontrak
  renounced tampak “bisa di-initialize”. Bangun hasil dengan penomoran bernama + `assert` panjang/isi yang **gagal
  keras** bila urutan berubah; sebelum melaporkan kandidat, konfirmasi perilakunya dengan pemanggilan tunggal
  (`cast call <addr> <selector> --rpc-url <rpc>`) di dua RPC.
- **Batasi laju PER HOST, lalu rotasi.** Menghajar satu RPC dengan belasan pekerja paralel berakhir `429` dan batch
  setengah-jawab (lihat di atas) — pasang jeda per host (mis. tenderly 0,9 dtk · publicnode 0,25 dtk) + rotasi RPC
  antar alamat, dan pensiunkan endpoint yang gagal beruntun (`references/rpc-pool-verifikasi.md`).
- web3.py v7: topics MUST have 0x prefix
- ethers v6: `HDNodeWallet.fromPhrase(mnemonic, undefined, path)` for derivation
- ethers v6: multicall uses `.staticCall()` not direct call
- ethers v6: `getAddress()` STRICT checksum required
- state_override: slot keys must be full 66-char hex strings
- Raw byte counting for opcodes has FALSE POSITIVES (PUSH data contains 0xff etc)
- publicnode.com: rate limited after ~50 calls
- 1rpc.io: getLogs limited to 5 blocks
- Ankr: now requires API key (2026)

