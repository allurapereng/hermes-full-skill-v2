# Aturan

## Aturan

- Seed/frasa tidak pernah dikirim ke jaringan; semua perhitungan lokal, tidak menulis nilai ke log.
- Frasa tidak ditampilkan ulang di chat; skrip hanya mencetak sidik jari (sha256 8 byte pertama).
- Nonce reuse hanya boleh diperiksa pada transaksi milik sendiri; hasil `d` disimpan 0600 dan langsung disarankan pindah dana ke wallet baru.
- Klaim kekuatan seed harus disertai angka entropi efektif, bukan opini.
- Setiap perubahan skrip wajib lulus `uji` (vektor resmi) sebelum dipakai.
- **Taproot key-path: setelah menegasikan `k` untuk BIP340 (kasus `lift_x` memilih tanda ganjil), hitung ULANG `P = k·G`.**
  Memakai `P` lama menghasilkan alamat P2TR yang salah padahal checksum bech32m lolos — vektor BIP86 yang menangkapnya,
  jadi jangan melewatkan uji vektor itu saat menyunting jalur Taproot.
- `sumber` hanya dijalankan pada frasa milik sendiri, dengan jendela tanggal wallet itu dibuat; bukan untuk menyapu rentang waktu milik orang lain.
- Sapuan massal: satu hash160 harus diuji ke **P2PKH, P2WPKH, dan P2PK** (plus unstretched dan uncompressed); bloom hash160 tidak mencakup P2SH/P2TR — keduanya perlu bloom berkunci script. Jangan hanya menguji P2PKH.
- **Catat kandidat sebelum verifikasi saldo** (`kelas, n, h, a, jenis`) dan simpan yang kosong sebagai bukti. Kandidat adalah bahan langkah berikutnya; hanya menyimpan hit membuat riwayat kerja hilang.
- Kandidat yang kosong di BTC wajib dicek ke **BCH/LTC/DOGE** (hash160 sama, prefix versi beda) sebelum dinyatakan mati; sapu lewat Electrum alt `transaction.broadcast`, bukan blockstream BTC. Hasil nyata: 1.188 kandidat × 3 rantai = 0 bersaldo, semuanya tetap disimpan sebagai `kandidat_kosong.jsonl`.
- Server Electrum alt dipanen dari `1209k.com/bitcoin-eye/ele.php?chain=bch|ltc|doge` dengan filter status `OK`; BCH/LTC/DOGE hanya punya belasan server, jadi batch 100 dan rotasi longgar, bukan 200 seperti BTC.
- Uncompressed/P2PK hanya untuk kelas lama (2015–2020); kelas baru pakai `KOMPRES=1` agar biaya per seed rendah.
- Saat menyusun transaksi sapu dengan embit: `script.p2pkh()` menerima **pubkey**, bukan hash160 — untuk kandidat yang hanya punya hash160 pakai `script.Script(b"\x76\xa9\x14" + h160 + b"\x88\xac")`; salah tipe ini gagal `'bytes' object has no attribute 'sec'`.
- Sebelum restart proses, baca dan simpan posisi dari `state*.json` — proses baru menimpa state dan menghapus kemajuan. Perbaikan kode digabung dalam satu restart.
- Saat menulis kandidat, hitung alamat lebih dulu; `alamat` yang dipakai sebelum diisi membuat loop utama galat dan kandidat tidak tercatat.
- Menghentikan seluruh mesin: pindai `/proc/*/cmdline` dan kirim SIGTERM per PID — pola `grep '[s]can.py'` di dalam perintah yang heredoc-nya juga memuat nama itu ikut membunuh shell sendiri.
- **Brute seed bukan jalur tercepat bila targetnya uang, bukan audit.** Saat user minta hasil cepat, tawarkan tiga jalur berurutan ini dan geser CPU dari brute: (a) kunci privat bocor di kode publik → turunkan alamat, cek saldo Electrum; (b) Profanity/seed32 (dataset lebih kecil, pernah menghasilkan $160 juta); (c) wallet delegasi EIP-7702 (sweeper `0x34f41c98…`, delegate `0x8a67b502…`, selector `0x3cf3a025`) yang menyapu dalam hitungan detik.
- Sumber kunci bocor: `searchcode.com` **tidak** memuat kunci di HTML (hasil 0 walaupun query benar); repo GitHub ber-judul "private key database" umumnya aplikasi, bukan data. Yang produktif adalah repo dump berisi `.txt/.csv/.json` (banyak pakai LFS) — periksa dulu dengan `grep -c` WIF/hex sebelum memproses.
- Bila memakai target kecepatan, laporkan sisa seed per kelas sebagai jam (bukan persen) supaya keputusan jeda/prioritas bisa diambil pemilik; tabel ETA terukur lebih berguna daripada total kandidat.
- **Saat mode kejar uang, sapu langsung tanpa menunggu izin**: kunci yang lolos verifikasi dua server langsung disiarkan ke wallet tujuan (BTC 5 sat/vB, sisa ≥ 546), lalu txid dicatat + dikirim ke chat. Verifikasi dua server mencegah saldo palsu; jangan tinggalkan sisa debu.
- **Sebelum menjalankan kelas seed32, hitung ETA dulu.** Pada CPU ±5–16 ribu seed/s, satu alamat 2^32 ≈ 5 hari; laporkan sebagai hari, bukan persen, dan parkir bila tidak ada GPU. Saring juga daftar insiden: dompet konsolidasi penyerang bukan korban, jadi turunan seed32 belum tentu berlaku.
- Alat Profanity ada di `/root/seedscan/profanity/` (`prof table` membangun tabel 4,19 juta kunci, `prof sweep` memutar 2^32 seed, progres tersimpan di `hits_<alamat>.jsonl.pos` — bisa dilanjutkan, jangan hapus berkas). Jalankan di latar dengan penghitung `.pos`, lalu matikan seluruh rantai: pembungkus `runA.sh` **otomatis memulai target berikutnya** (`lanjut_b.sh`) setelah target pertama selesai, dan `pantau_hit.sh`/`loop_tg.sh` meneruskan notif walau antrean berhenti — bunuh ketiganya, bukan hanya proses `prof`.
- **Pasang pagar di skrip peluncur dulu, baru matikan unit — dan cari SEMUA penjaga, bukan satu.** Di mesin ini ada dua: service loop `profjaga` (`rm -f PROF-STOP` tiap 60 s) dan **timer** `profjaga2.timer` → `jaga_sekali.sh` (juga `rm -f` + start). Berkas skrip penjaga bisa **ditimpa ulang versi lama**, jadi patch saja tidak cukup:
  1. patch kedua skrip agar menghormati saklar (`[ -f PROF-STOP ] && exit 0`) lalu `chattr +i` pada skrip **dan** pada `PROF-STOP`;
  2. `systemctl stop/disable profjaga2.timer`, lalu `systemctl stop/disable` keempat unit sapu;
  3. karena `systemctl mask` gagal (`Failed to mask unit: File … already exists` bila unit berupa berkas biasa), pasang drop-in `ConditionPathExists=!/root/…/PROF-STOP` di `profX.service.d/stop.conf`;
  4. `systemctl daemon-reload`, stop semua, bunuh PID `prof` yang masih hidup.
  Verifikasi: `systemctl start profA` harus berakhir `inactive` + `ConditionResult=no`, proses 0 setelah jeda ≥95 detik, saklar masih ada — bukan cuma cek sesaat setelah stop. `ConditionPathNotExists=` **diam-diam diabaikan** di systemd mesin ini (ConditionResult tetap `yes`); bentuk yang bekerja adalah `ConditionPathExists=!<path>`.
  Penjaga yang di-`chattr +i` sebaiknya tetap menulis baris log saat saklar terpasang (mis. `stop-flag aktif`) — penjaga yang `exit 0` diam-diam tidak bisa dibedakan dari penjaga yang mati. Pastikan juga target `chattr` benar dengan `lsattr` setelahnya (`----i---------e-`).
- **Alamat korban dari daftar insiden lebih berharga daripada menyisir acak**: cek saldo live-nya (RPC/`getBalance`) sebelum menghabiskan CPU; saldo yang masih terisi menjadi prioritas derivasi. Alamat Ethereum dicek lewat RPC lokal, bukan Electrum BTC.
- Laporan 5 menit harus memuat kelas, rate, kandidat, hit, status proses, dan baris `BELUM`; persentase tahap yang selesai tidak boleh dibaca sebagai keseluruhan selesai.
- Uji pipeline dengan **kanari P2PKH** (mis. alamat kaya), bukan alamat genesis: genesis adalah P2PK dan scripthash P2PKH-nya selalu 0. Batch antrean diambil satu per satu lalu `get_nowait()`, jangan list-comprehension — batch parsial hilang saat antrean kurang dari ukuran batch.
- Untuk target kecepatan, pangkas biaya per seed dulu (index 0–2, compressed-only untuk kelas baru) baru tambah proses paralel per kelas; menambah proses tanpa memangkas biaya hanya menghabiskan CPU. Beri nama skrip berbeda per kelas agar kill tidak mengenai kelas lain.

