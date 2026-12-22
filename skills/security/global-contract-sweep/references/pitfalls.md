# Pitfalls

## Pitfalls
- Berkas kandidat WAJIB tetap satu objek per baris (JSONL). `json.dump(lista, f)` sekali menulis satu baris raksasa dan merusak semua pembaca yang menghitung per baris — setelah mengurutkan, tulis ulang dengan `for x in rows: f.write(json.dumps(x)+"\n")`.
- RPC publik sering 429 saat 6 pekerja; wajib rotasi + retry, dan tandai `rpc_gagal` agar diulang.
- Sourcify bisa kosong untuk rantai kecil — jangan anggap “tidak ada kontrak”.
- Jangan pakai `pkill` di VPS bersama; matikan lewat PID/PM2.
- `mesin_untung.set_rpc()` wajib dipanggil per shard (module global bersifat thread-local); lupa memanggilnya membuat shard memakai pool rantai lain.
- Jangan menilai `initialize()` hanya dengan satu selector: kontrak 4337/modular memakai `initialize(address,bytes)` (`0xd1f57894`), bukan `initialize()` (`0x8129fc1c`). Satu selector saja menghasilkan false positive “bisa diambil alih”.
- Kelas baru yang cuma menandai "admin kosong" belum tentu beruang: periksa juga `owner()` (17 dari 18 kandidat ternyata ber-owner EOA) dan saldo. Kandidat tanpa dana tetap dicatat, tapi jangan diprioritaskan di atas K11.
- Deteksi selector/kelas pada alamat proxy wajib membaca kode impl (`eth_getStorageAt` slot impl), karena proxy mini hanya berisi delegatecall.
- Jangan memotong field `owner` saat menyimpan bukti (`owner[:20]`). Alamat hex 20 karakter pertama
  selalu `0x000000000000000000`, sehingga semua kandidat terbaca “owner kosong” dan triase K12/K4
  salah total. Simpan `"0x" + hasil[-40:]` (atau nilai penuh) — alamat nol yang asli tetap terlihat.
- Hitung baik-baik cap waktu putaran: `subprocess.run(..., timeout=N)` yang habis akan mengulang
  putaran yang sama tanpa kemajuan. Restart PM2 yang naik terus + tidak ada baris hasil baru =
  timeout loop, bukan “sedang bekerja”.
- Format berkas masukan penyapu kelas: `detect_fast.py` mengambil token pertama tiap baris
  (`split()[0]`) lalu mencocokkan alamat 42 karakter. Menulis `rantai:alamat` ke alat itu
  menghasilkan **0 alamat diproses tanpa pesan galat** (terukur: 10 baris -> "0 alamat dalam 0,0 dtk").
  `detect_mass.py` justru MENERIMA `rantai:alamat`; jangan tertukar.
- Penanda "sudah disapu" harus menyimpan alamat polos. Kalau yang disimpan `rantai:alamat`,
  perbandingan dengan alamat di daftar sumber tidak pernah cocok dan putaran berikutnya
  mengerjakan ulang alamat yang sama.

