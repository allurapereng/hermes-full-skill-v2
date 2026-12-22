# Beats

Satu sudut per pengiriman. Tempel profil operator di setiap pengiriman. Minta bentuk jawaban yang terbatas. Semua pengiriman dalam satu giliran.

| Beat | Inti prompt | Minta |
| --- | --- | --- |
| channel-scout | Sapu semua kanal tempat kerja AI dijual atau dimonetisasi, tanpa filter | 6-10 kandidat, satu baris masing-masing, tanpa verifikasi |
| marketplace-demand | Baca marketplace freelance dan gig untuk permintaan layanan AI | Harga gig nyata, volume order, jumlah ulasan, ceruk jenuh vs belum terlayani |
| forum-field | Gali Reddit, Indie Hackers, HN, Discord, forum ceruk untuk penghasilan dan kegagalan tangan pertama | Angka bernama, timeline, tool, plus kisah kegagalannya |
| video-mining | Tambang YouTube dan platform video untuk kreator yang mendokumentasikan penghasilan AI nyata | Taktik, angka, timeline dari transkrip dan komentar |
| service-playbook | Bisnis layanan siap-pakai dan play bisnis lokal | Apa yang dibayar pemilik, harga acuan, cara mendapat klien, risiko pengiriman |
| content-distribution | Kanal tanpa muka, SEO programatik, afiliasi, lisensi | Bukti trafik dan penghasilan plus risiko platform masing-masing |
| micro-product | Micro-SaaS, ekstensi, plugin, direktori, wrapper | Bukti MRR, kanal distribusi, usaha build, tingkat kegagalan |
| earnings-verifier | Ambil kandidat berangka dan coba patahkan | Tier, cek koroborasi, kebaruan, apa yang tidak tahan uji |
| cost-margin | Bangun tumpukan biaya nyata | Harga API dan langganan, overhead, volume impas, margin efektif |
| launch-strategist | Ubah yang lolos jadi peluncuran konkret | Biaya terperinci, harga persis, dua minggu pertama hari-per-hari, mode kegagalan |

## Aturan

- Beat generator (tujuh pertama) hanya mengembalikan kandidat. Mereka tidak memverifikasi.
- Beat verifikasi tidak pernah menerima klaim apa adanya dan tidak pernah menerima "banyak orang bilang".
- Strategist hanya melihat kandidat yang lolos kedua pass tekanan.
- Sempitkan beat ke level dan modal operator sebelum dikirim. Beat build untuk pemula tanpa modal build itu sia-sia.
- Tidak ada tool sub-agent → satu beat per giliran, berlabel `[BEAT: <nama>]`, benar-benar memakai tool web.
