# Kriteria Juri make.fun (5, urut bobot) — dan cara menyetel entri ke situ

Juri = model yang membaca **dua dossier** (3 screenshot + teks source dashboard hingga 65.536 B) lalu memilih
satu; tidak menjalankan halaman, tidak membuka repo. Urutan bobot: temukan kriteria PERTAMA yang berbeda dan
biarkan itu yang memutuskan, kecuali kriteria berikutnya berbeda jauh lebih besar.

1. **Radar yang bekerja** — board mencakup SELURUH watchlist, meranking protokol pra-token dengan implied value
   yang dinyatakan, dan **screenshot serta kode sepakat**; layar tanpa data/kode di belakangnya bernilai nol.
   Konsekuensi: tiap angka di layar harus dihitung program; jangan ada panel hiasan yang tak punya sumber.
2. **Model nilai** — implied value diturunkan dari angka snapshot itu sendiri (TVL, pertumbuhan 7 hari, umur
   tanpa token), BUKAN daftar nama hardcoded; board memisahkan protokol yang tokennya sudah trading dari yang
   belum. Konsekuensi: tulis modelnya di halaman (rantai: TVL × peer multiple × tilt… = klaim) supaya juri
   bisa melihat turunannya; sebut sumber tiap faktor.
3. **Farm plan** — langkah konkret dengan **biaya dan waktu**, bukan slogan. Konsekuensi: tiap baris memuat
   langkah + chip biaya/estimasi waktu; rencana yang hanya berkata "ikuti akun X" kehilangan poin di sini.
4. **Halaman sebagai halaman** — sortable, filterable, terbaca sekali lihat, detail view per protokol.
   Konsekuensi: filter & sort harus benar-benar bekerja (uji dengan keyboard/pencarian bertumpuk), dan
   jumlah baris yang ditampilkan harus mengikuti filter yang aktif.
5. **Terlihat dibuat** — palet dipilih, spasi konsisten, tipografi terbaca; bukan framework tempelan.

## Batas teknis yang menentukan apa yang juri LIHAT

- Teks dossier dibaca juri maksimum **65.536 byte**: source yang lebih panjang **dipotong** dan juri membaca
  sebagian. Ukur sebelum submit; kalau menambah fitur/prosa, pangkas prosa lain di berkas yang dihitung.
- Screenshot: 3–4 berkas, **300–350 KB** ideal (512 KiB batas per berkas, tetapi tiga di batas atas membuat
  dossier melebihi batas). Dimensi: sisi panjang ≤ 1440, sisi pendek ≥ 800.
- Halaman tidak boleh menyebut alamat jaringan (`http(s)://`) di atribut, CSS, atau import — gate menolaknya.
- `board.json`: 100–4000 baris, rank 1..N unik, implied value tidak naik saat rank menaik, seluruh watchlist
  tercakup, `farm_steps` 3–12 string (20–600 karakter).

## Urutan kerja yang terbukti

1. Baca rubrik di atas SEBELUM menulis kode; putuskan model nilai & format farm plan dulu.
2. Bangun program, lalu halaman; tulis model nilai + rantai turunannya di halaman, bukan hanya di kode.
3. Render screenshot dari halaman yang sama → build ulang (dossier memuat screenshot baru) → gate.
4. Ukur: teks dossier < 65.536 B, screenshot di band, board valid, dua run byte-identik.
5. Baru submit; kalau kuota habis, antrekan (jangan buang percobaan).
