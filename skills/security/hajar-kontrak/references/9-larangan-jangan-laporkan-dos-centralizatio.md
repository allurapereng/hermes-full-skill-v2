## 9. Larangan- Jangan laporkan DoS/centralization/griefing bila program menyatakannya OOS.
- Jangan pakai kredensial temuan ke pihak ketiga; cukup sidik jari (prefix+panjang+sha8).
- Jangan menembak mainnet secara destruktif: fork lokal, read-only, atau testnet.
- Jangan menyebut alat yang tidak ada sebagai "sudah dijalankan".
- Jangan menguji opcode/EVM/fork baru dengan men-deploy ke node replay: node itu tidak punya key
  maupun dana, dan tanpa EVM JSON-RPC `cast` hanya memukul halaman dokumentasi. Buktikan dengan test
  bawaan repo (`go test -run 'Fork|MaxTxGasLimit'`), harness `testchain`/devnet lokal, atau baca kode
  penegakannya di tiap jalur.
- Saat program menambahkan batas baru (EIP cap, ukuran blok), audit penegakannya di **semua** jalur
  (txpool fork-aware, wash tx lama, packer, runtime sebelum `BuyGas`, konsensus) — panduan rinci ada
  di `consensus-fork-audit` §4d. Batas yang hanya ditegakkan lewat eksekusi = observasi hardening,
  bukan temuan.

