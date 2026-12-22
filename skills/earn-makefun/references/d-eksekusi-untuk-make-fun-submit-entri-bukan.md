# d. Eksekusi — **(untuk make.fun: submit entri, bukan launch token)**

### d. Eksekusi — **(untuk make.fun: submit entri, bukan launch token)**
1. Jalankan kit bounty (`init` **di dalam sesi build** supaya penanda `thinking_fresh` lulus)
2. Kerjakan deliverable sungguhan di dalam repo entri; simpan bukti
3. Jalankan `check` sampai **0 fail**; perbaiki, jangan dibiarkan ada 1 pun yang gagal
4. Submit → catat `submission_id` ke `hasil.jsonl` + baris metri. Dua hal yang wajib ada di perintah submit:
   - **`--title "<frasa sendiri>"`** — tanpa flag ini situs memakai judul brief dan entri tampil generik;
     pola pemenang: 2–5 kata atau `Nama: mekanisme spesifik` (lihat `makefun-winning-patterns`).
   - **API key lewat env `MAKEFUN_API_KEY`**, bukan `--api-key` di argv: argv terbaca di `ps` dan di log mana pun.
   - **Claim code dicetak SEKALI di keluaran submit** (`claim code AF-XXXXX-…`) dan tidak dikirim ulang. Salin ke
     `hasil.jsonl` bersamaan dengan `submission_id`; tanpanya klaim hadiah bergantung pada sesi web pemilik.
     `makefun status --submission <id>` menampilkannya lagi hanya bila API key disertakan.
5. **Kirim bukti ke chat operator begitu submit berhasil**: `submission_id`, sha commit, ukuran bundle, dan
   **berkas gambar karya** (screenshot / `entry.png`) sebagai lampiran. Operator menilai hasil dari chat, bukan
   dari disk — entri yang tidak dilampiri gambar dianggap belum dikerjakan. Kalau entri belum tampak di daftar
   terbaru (kolam besar: ratusan entri masuk per jam), cari berdasarkan **judul** di beberapa halaman pertama
   `?limit=100&cursor=…` sebelum menyimpulkan gagal kirim; status `preparing`/`submitting` sudah berarti diterima.
6. **Verifikasi di server, bukan di CLI**: `GET /api/submissions/<submission_id>` (header `x-api-key`).
   `status: failed` + field `error` memuat ALASAN gate (mis. `rejected: thinking_reproduces: 222 of 10522
   counted lines (2.1%) ... main.ts has no authored line`). Submit yang "terkirim" tetap nol nilai kalau gate
   menolak — dan profil publik (`/u/<handle>`) hanya menghitung entri VALID, jadi angka "entered N" yang kecil
   berarti mayoritas submission kita gagal gate, bukan hilang dari sistem.

