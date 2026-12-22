## Kolam target: dedup permanen + jembatan inventaris (jangan sapu ulang alamat yang pernah diperiksa)

Operator menilai mesin dari **alamat BARU yang diperiksa**, bukan dari jumlah percobaan — jadi kolam harus punya
penanda permanen dan hanya menerima yang belum pernah diperiksa:

1. **Satu berkas penanda "sudah diperiksa"** (satu alamat per baris) + state yang menyimpannya; penyapu membuang
   alamat yang ada di situ sebelum memilih kandidat. Tanpa ini, pembersihan/restart membuat mesin mengulang kandidat
   yang sama berhari-hari dan laporan terlihat "jalan" padahal nol informasi baru.
2. **Jembatan inventaris → kolam**: sumber inventaris (Sourcify verified-terbaru lintas rantai, log `PoolCreated`,
   `tx.to == null` = deploy baru) menulis berkas kolam berisi `{alamat, rantai, sumber}` HANYA untuk alamat yang
   belum ada di penanda; penyapu membacanya sebagai kolam, bukan menyapu sendiri dari nol. Pisahkan peran: penemu
   menulis kolam, penyapu menembak, tidak ada dua penulis pada berkas yang sama.
3. **Aturan provenance inventaris** (supaya kolam tidak berisi sampah): checksum EIP-55 diverifikasi (bukan diterima
   apa adanya), chainid dari sumber otoritatif (jangan disimpulkan dari simbol/nama), `eth_getCode` non-kosong
   (kosong dilabeli `eoa_or_empty`, JANGAN dibuang diam-diam), dedup per `(chainid, alamat-huruf-kecil)`, dan
   "belum terverifikasi" dicatat sebagai temuan (`verified:false`), bukan diisi "terverifikasi" karena ada ABI.
   Kandidat yang gagal gerbang masuk **karantina ber-alasan**, bukan dihapus — supaya bisa diaudit.
4. **Ukur dulu di lingkup kecil**: 2–3 rantai, beberapa ratus alamat, lalu periksa rasio karantina. Karantina di atas
   ~5% berarti extractor/gerbang yang salah (checksum, chainid, endpoint API) — perbaiki itu sebelum menyapu besar.

Pitfall: **folder kolam = antrean.** Penyapu yang membaca semua `*.jsonl` di satu folder akan menelan berkas hasil
apa pun yang ditulis ke sana (laporan temuan, ringkasan) dan mulai menembak alamat yang bukan target. Tulis berkas
hasil di luar folder kolam atau beri prefiks yang disaring penyapu.

