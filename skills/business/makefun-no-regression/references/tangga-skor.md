# Tangga skor — cara mengumpulkan dan membacanya

Tanpa tangga skor, entri ulang hanya bisa dibandingkan dengan perasaan. Ini cara mendapat angkanya
sendiri, plus bentuk tabel yang dipakai Hukum 1 & 2.

## Dua sumber angka yang BERBEDA untuk entri yang sama

| Sumber | Perintah | Skala | Dipakai untuk |
|---|---|---|---|
| owner view | `GET /api/submissions/<id>` → `scores[0].performance.judge.win_rate_micro` | mikro /1.000.000 | memilih final pick |
| daftar publik | `GET /api/competitions/<slug>/submissions?limit=100&cursor=…` → `score.value` | mikro /1.000.000 | menghitung rank |

Selisih keduanya bisa ~0,7 poin untuk entri yang sama. **Jangan mencampur keduanya dalam satu tabel** —
rank yang dihitung dari daftar publik tidak boleh dibandingkan dengan skor owner view.

`/leaderboard` selalu `items: []` + `metrics_withheld: true` (bahkan dengan API key) → rank harus dihitung
sendiri: paginasi PENUH semua halaman (limit maksimum 100; di atas itu HTTP 400), urutkan skor,
rank = 1 + jumlah skor lebih tinggi, tulis sebagai rentang bila ada seri (tie-break resmi = byte dossier).
Paginasi yang berhenti di beberapa ribu baris memberi "top" palsu.

## Bentuk tabel tangga (satu baris per entri, urut submit)

```
versi | submission id (8 char) | skor | delta vs terbaik | APA yang berubah (satu kalimat) | kelas
```

Kolom terakhir memakai nama kelas dari `scripts/gerbang.py --kelas` — itu yang membuat tabel bisa
dipakai untuk memprediksi entri berikutnya, bukan hanya mengenang.

## Contoh tangga nyata (bounty news-image, halaman 1 MiB)

| versi | skor | delta | yang berubah | kelas |
|---|---|---|---|---|
| v1 | 97,7084 | −0,46 | versi dasar 29 cerita | — |
| v3 | 96,3141 | −1,85 | hero ditukar, footer dikecilkan | tukar_gambar + kecilkan_huruf |
| v4 | 98,0407 | +0,33 | bar region diisi jumlah per region | tulis_ulang_elemen |
| v5 | 97,7490 | +0,04 | 12 ilustrasi diganti foto wire | ganti_cerita |
| v6 | 97,9941 | −0,05 | +1 baris masthead | tambah_baris |
| **v7** | **98,1660** | **0,00** | dek diisi aritmetika hari | tulis_ulang_elemen |
| v8 | 97,2946 | −0,87 | 9 foto diganti | ganti_cerita |
| v10 | 97,5909 | −0,58 | strip 6 angka di kotak | tambah_blok |
| v12 | 96,9381 | −1,23 | 9 kartu lega 150 px | ubah_komposisi |
| v15 | 95,3746 | −2,79 | 13 kartu lega, warna masuk rentang juara | ubah_komposisi |

Dua pelajaran yang hanya terlihat kalau tangga lengkap:

1. **Dua versi berbeda bisa memberi skor IDENTIK** (v6 = v9, v2 = v11 pada bounty lain). Artinya juri menilai
   *kelas pembacaan*, bukan detail tata letak — variasi kosmetik tidak layak memakai kuota.
2. **Versi yang paling "enak dibaca" bisa paling rendah** (v12: teks besar, 9 kartu → 96,94). Kenyamanan
   visual bukan proksi skor.

## Jebakan operasional

- **Kuota dihitung PER BOUNTY, bukan per akun**: pesan "today's entries are spent" berlaku untuk bounty itu
  saja; bounty lain masih bisa disubmit hari yang sama. Jangan menyimpulkan kuota global.
- **Skor bergerak antar ronde**, dan entri yang masuk setelah cutoff baru dinilai di ronde berikutnya — catat
  ronde saat skor dicatat, jangan membandingkan skor dari ronde berbeda seolah satu garis waktu.
- **Artefak lawan bisa dibedah** lewat `GET /api/submissions/<id>/artifact.webp?phase=dev|final`; kalau 404
  (banyak entri teks satu-baris), lewati — jangan menghabiskan waktu pada yang tidak bisa dibaca.
- **Skor anomali** (0,01 %, >100 %) berasal dari skala berbeda antar bounty; jangan dipakai sebagai patokan
  maupun sebagai "juara" pembanding.
