# Playbook discovery

Urutan itu penting. Paling murah dan paling bersinyal lebih dulu. Laporkan apa yang berhasil, bukan teori pencarian.

## 1. Operator di dalam aplikasi

- `"frasa persis"` — string berkutip, mencocokkan teks pesan.
- `from:<username>` — batasi ke satu penulis.
- `#hashtag` — kanal menandai arsipnya sendiri.
- `@channel query` — cari di dalam satu kanal.
- Filter pencarian global — tab Chats / Channels / Media mempersempit cepat.
- Pencarian terbatas folder — taruh kanal kandidat di satu folder, cari hanya di situ.
- Saved Messages sebagai indeks sementara — forward temuan ke sana, ia menyimpan tautan asal.

## 2. Permukaan web

- `https://t.me/s/<channel>` — arsip publik, tanpa login. Tambahkan `?q=<istilah>` untuk mencarinya, `?before=<msg_id>` untuk memundurkan halaman. Ini trik paling berguna; ia melewati dinding riwayat dalam aplikasi.
- `https://t.me/<username>` — kartu profil: bio, jumlah subscriber, chat tertaut.
- `https://t.me/+<hash>` dan `https://t.me/joinchat/<hash>` — resolusi undangan.
- `tg://resolve?domain=<username>` — deep link klien.

## 3. Dork

- `site:t.me "joinchat" <topik>`
- `site:t.me/s/ <topik>`
- `site:t.me <topik> "subscribers"`
- `site:t.me/s/ "<frasa>"` — frasa di dalam post yang diarsipkan.
- `"t.me/+" <topik>` di mesin umum — hash undangan yang ditempel di luar Telegram.

## 4. Penelusuran

- Kolom komentar kanal besar: grup diskusi yang tertaut di situ tempat ceruk itu sebenarnya hidup.
- Provenans forward: forward post ke Saved Messages, ketuk headernya, baca asalnya. Ulangi.
- Rantai tautan bio: bio akun yang dikenal menunjuk ke hub, hub menunjuk ke jaringannya.
- Katalog publik dan agregator statistik: urutkan menurut pertumbuhan, bukan ukuran, untuk menangkap kanal yang sedang naik.
- Bot indeks pesan: mereka menyimpan apa yang pencarian resmi buang.

## 5. Verifikasi sebelum merekomendasikan

- Jumlah subscriber dan tanggal post terakhir. Mati >30 hari = sebut apa adanya.
- Kanal publik vs grup privat: `t.me/s/` hanya jalan di yang publik.
- Tanda funnel berbayar: paywall sebelum konten, alamat kripto di pinned post, "DM untuk gabung".
- Pola scam: kanal baru dengan angka klaim besar, konten hasil forward belaka, tautan undangan yang kedaluwarsa dalam sehari.

## Bentuk keluaran

Percobaan bernomor secara berurutan, masing-masing dengan kueri atau URL persisnya. Lalu bentuk temuan versus jalan buntu. Tanpa kuliah.

## Pagar

Cari, mengamati arsip publik, dan membuka resolusi hash: boleh. Mass-join, mass-DM, auto-add anggota, scraping grup/kanal privat tanpa izin: tidak — pola itu yang membuat akun/bot kena ban platform, di samping melanggar privasi penghuninya. Untuk isi grup privat: izin pemilik atau API resmi.
