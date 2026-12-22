# lanjutan

- **Selalu simulasi sebelum kirim** (`simulateTransaction` dengan `sigVerify:false` + cetak `logs`): galatnya menyebut sebab persis. Mengirim langsung hanya menghasilkan `-32002 Transaction simulation failed` tanpa keterangan.
- Relay membatasi per-IP: beberapa quote beruntun → `429`; tunggu 60-70 detik lalu satu panggilan, jangan retry rapat (retry 6/12/18 detik tetap kena).
- Saldo yang terlalu kecil untuk bridge tetap lebih baik dipakai di rantai asalnya: USDC $1,3 di Solana hanya bernilai setelah SOL debu tersedia, sedangkan di rantai tujuan nilainya jauh melebihi kebutuhan gas.


