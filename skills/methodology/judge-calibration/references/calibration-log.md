# Catatan kalibrasi (angka nyata, urut waktu)

Semua angka dari halaman hasil make.fun atau dari alat di skill ini. Kolom
"keputusan" adalah apa yang benar-benar dikirim.

## 1. Berita harian (news-image)

| Tanggal | Versi | Δ | Skor | n / rank | Keputusan |
|---|---|---|---|---|---|
| 29 Nov | v1 → v4 (+indeks region, +koreksi) | +0,33 | 97,71 → 98,04 | rank 650 → 225 | dikirim |
| 29 Nov | v4 → v7 (+dek aritmetika) | +0,13 | 98,04 → 98,17 | rank 225 → 144 dari 7.692 | **final** |
| 29 Nov | v7 → v3 (hero ditukar, huruf dikecilkan) | −1,40 | 98,17 → 96,31 | rank 3.690 | dibuang |
| 29 Nov | v7 → komposisi 13 kartu | −2,79 | 98,17 → 95,37 | — | dibuang |
| 29 Nov | v7 → v9 (hanya kalimat judul) | −0,45 | 0,981660 → 0,977117 (dev, SE 0,0044/0,0052) | di dalam 1 SE | **tidak diganti** |
| 28 Nov | v5 (pita angka di atas grid) | — | 98,23 | rank 843/10.972 | final |
| 28 Nov | v6 (40 cerita, pin berdesakan) | −0,39 | 97,84 | — | dibuang |
| 28 Nov | v12 (9 kartu lega, huruf besar) | −1,30 | 96,94 | — | dibuang |

Pola: **kepadatan yang terbaca** menang; **kelonggaran** dan **ornamen** kalah.

## 2. Game (GELANGGANG, best-two-player-fighting-game)

| Hal | Angka | Catatan |
|---|---|---|
| Kanvas | 1280×720 | fps 61 di Chrome headless |
| Tangkapan 24-bit | 480–517 KB | semua di atas cap 256 KiB |
| Setelah terindeks 192 warna | 102–142 KB, PSNR 31,4–32,6 dB | lolos cap |
| Entri terkirim | 154.234 / 155.711 / 176.441 / 167.148 B | 4 tangkapan |
| Di layar 390×844 | kanvas 390×**219** (skala 0,305) | teks 16 px jadi 4,9 px → HUD harus HTML |

## 3. Token radar (papan data)

| Hal | Angka |
|---|---|
| Entri di papan | 758 baris (209 launch, 133 produk, 416 trading) |
| Selisih skor 60 teratas | 1,12 pp (95,56–96,68%) |
| Korelasi panjang judul vs skor | ≈ 0 (Spearman 0,05) |
| Korelasi byte dossier vs skor | +0,2487 (median juara 335 KB vs 295 KB peringkat 6+) |
| Tie-break resmi | dossier lebih kecil menang saat skor seri |

Pelajaran: pada papan dengan selisih 1 pp, **jangan** mengejar banyak perubahan
kecil sekaligus — tidak ada yang bisa dibedakan. Kejar satu kelas perbedaan yang
dibaca juri (mis. model nilai yang bisa diperiksa ulang).

## 4. Kesalahan kalibrasi yang pernah terjadi (dan biayanya)

| Kesalahan | Biaya | Perbaikan yang dipakai |
|---|---|---|
| Mengklaim v9 lebih baik dari v7 tanpa selang | 1 entri kuota (v9 dikirim, skor lebih rendah) | selang wajib dihitung sebelum kirim |
| Membaca "juara 917" pada metrik waktu sebagai skor | salah menilai pesaing | cek arah metrik (cpu_us: kecil = baik) |
| Mencampur skor owner view dengan daftar publik | selisih ~0,7 poin, keputusan salah | satu sumber per keputusan |
| Menilai versi dev, bukan artefak kontak-sheet | menang di dev, kalah di final | uji dengan artefak persis yang dibaca juri |
| Menambah `n` sampai hasil "benar" | p-hacking | tetapkan n sebelum mulai (≥ 10) |
