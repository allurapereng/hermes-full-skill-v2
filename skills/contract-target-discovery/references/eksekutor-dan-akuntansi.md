# Eksekutor on-chain & akuntansi biaya

Dipakai saat kandidat sudah lolos dan kita benar-benar mengirim transaksi. Isi: pola eksekutor flash loan, gerbang simulasi, pilihan kontrak yang layak dicoba, rotasi RPC, dan pencatatan untung/rugi.

## Kontrak eksekutor (sekali deploy, banyak panggilan)

Jangan bangun PoC ulang per peluang — deploy satu kontrak yang menerima parameter pekerjaan:

- Pinjam lewat Balancer V2 Vault (`0xBA12222222228d8Ba445958a75a0704d566BF2C8`, fee 0) → swap di pool murah → swap di pool mahal → bayar pinjaman → laba dikirim ke owner.
- `run(...)` **mengembalikan laba (wei)** dan revert bila di bawah `minProfit` — sehingga bisa disimulasikan `eth_call` tanpa biaya.
- Arah swap ditentukan dari `token0()` tiap pool (`zeroForOne`), bukan dari urutan argumen; batas harga `MIN_SQRT+1` / `MAX_SQRT-1`.
- Kontrak yang dipakai cukup satu, owner = wallet kerja; sediakan `tarik(token)` untuk menyapu sisa.

Template: `scripts/` tidak menyimpannya — simpan salinan kontrak yang sudah terbukti di repo kerja dan catat alamatnya di ledger sebelum dipakai ulang.

## Gerbang sebelum kirim (urutan baku)

1. `eth_call` ke eksekutor dengan `--from <wallet>`; baca nilai kembalian = laba yang diharapkan.
2. Lolos hanya bila `laba > max(min_usd, N x biaya_gas)` dengan `N >= 5` dan `min_usd` sekitar $0,10.
3. **Pagar nilai**: sebelum panggilan apa pun, cek kontrak benar-benar memegang nilai (USDC+WETH ≥ $0,05). Kontrak berdebu hanya membakar fee — lewati tanpa transaksi.
4. Kirim dengan `--gas-limit` eksplisit (600k untuk dua swap), lalu baca receipt.
5. **Verifikasi dari saldo kita** (WETH/USDC/ETH sesudah tx), bukan dari `status: 1`; tanpa kenaikan saldo tulis `tidak` dan lanjut.
6. Saklar berhenti + ambang gas minimum (mis. 0,0008 ETH) wajib ada di loop, bukan di kepala operator.

## Kontrak mana yang layak dicoba

- Buang `kode > ~12.000 byte` (pool/router aktif): saldonya milik pengguna dan fungsinya butuh argumen posisi/tick.
- Prioritaskan `kode 500–8.000 byte` yang memegang token — bentuk vault/escrow.
- Jangan mengurutkan berdasarkan flag `prioritas`: flag itu sering menandai kontrak berkode kecil bersaldo nol. Urutkan berdasarkan nilai saldo.

## RPC saat banyak pekerja

Banyak worker/agent paralel membuat endpoint publik balas 429/525 dan **galat itu senyap**: `cast call` mengembalikan kosong, saldo terbaca 0, kandidat tampak kosong. Karena itu:

- Simpan daftar RPC (4–6 endpoint) dan rotasi acak per panggilan; ulangi transien 3x dengan jeda sebelum menyimpulkan kosong.
- **Uji sehat endpoint dengan `eth_call`, bukan `eth_blockNumber`.** Penyedia bisa lolos uji blok tapi menolak panggilan dengan `-32000 The method eth_call is not supported`; kalau hanya blok yang diuji, mesin menganggap endpoint sehat lalu semua gerbangnya gagal senyap. Saring dengan `cast call <token> "balanceOf(address)(uint256)" <wallet>` — hanya yang menjawab yang disimpan.
- **`stdout` kosong + `stderr` kosong = RPC gagal, bukan sukses.** Gerbang `eth_call` yang hanya memeriksa "tidak revert" akan meloloskan fungsi yang sebenarnya mati. Untuk gerbang, wajibkan **ada data kembalian**; fungsi yang memang tidak mengembalikan nilai diperlakukan sebagai kandidat yang baru terbukti setelah dibaca receipt-nya.
- **Pembaca saldo gas harus mencoba beberapa RPC dan hanya percaya nilai > 0.** Satu endpoint gagal → fungsi balik 0 → loop menyimpulkan "gas habis" lalu tidur 10 menit padahal saldo ada. Jeda saat gas dianggap kurang juga dipendekkan (60 dtk) supaya cepat pulih.
- `bal()` yang tidak tahan balasan kosong akan mematikan runner di tengah (`IndexError`); bungkus dengan retry.
- Runner panjang dijalankan di latar dan harus bisa **dilanjutkan dari indeks** (`mulai`), bukan mengulang percobaan yang sudah kosong.
- Skrip sekali-jalan yang dijalankan PM2 langsung akan `errored`; bungkus dengan loop (`while true; … sleep N`) dan simpan proses penjaga yang menyalakan ulang mesin yang mati. Saklar berhenti = berkas penanda yang dicek di kepala loop.

## Akuntansi untung/rugi

Operator menanyakan saldo dan status untung/rugi dengan angka. Yang benar:

- Hitung biaya dari rantai: `eth_getTransactionReceipt` tiap hash → `gasUsed x effectiveGasPrice`. Jangan pakai dugaan.
- Kelompokkan pengeluaran per jenis (deploy, approve, tembak kelas A/B) dan sebut jumlah tx serta rata-rata biaya per tx.
- Tulis pemasukan sebagai nol bila memang nol; jangan menyebut nilai bounty/hadiah sebagai pemasukan.
- Laporkan saldo sekarang, total keluar, dan persentase terhadap modal gas — bukan narasi.

## Pitfalls

- `status: 1` + `gasUsed ≈ 22.080` + `logs` kosong = fallback menelan panggilan, dana tidak pindah.
- Saldo kontrak yang berubah antar blok bukan bukti; hanya saldo wallet kita yang sah.
- Menghabiskan semua selektor di satu kontrak ber-fallback membakar gas tanpa informasi — batasi 2–3 varian per kontrak.
- Deploy sekali jauh lebih murah daripada menulis PoC per peluang, tapi tetap hitung: deploy ~1,2 juta gas.
- Jangan menjalankan dua runner yang menyentuh kontrak sama berurutan tanpa koordinasi: nonce bentrok dan biaya dobel.
- Menembak antrean tanpa pagar nilai = membakar fee untuk kontrak berdebu; pagar $0,05 memotong mayoritas percobaan sia-sia.
- Antrean yang sudah ditandai "selesai" karena satu kali revert akan terkunci; sediakan berkas penanda yang bisa dihapus (`tembak-<label>.done`) dan catat **alasan gugur** per baris supaya tidak buta.
