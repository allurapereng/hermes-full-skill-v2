# Pelajaran visual — catatan tiap iterasi

Format: tanggal · karya · perubahan satu variabel · hasil · pelajaran

## 2026-11-25 · news-image-20261123 (entri kita, tempat 1702)
- Fakta: A2 poster, masthead tanggal dominan, 1 hero + 6 grid + 3 brief = **10 cerita**, tag lokasi tiap item, ikon datar, palet putih-hitam + aksen per kategori.
- Pembanding pemenang: `Monday 23 November 2026 World Frontpage: **35 Dated Stories, 9 Regions, 14 Fields**`.
- Pelajaran: **kepadatan informasi yang dihitung** mengalahkan kerapian kosong. 10 → 35 cerita adalah selisih kelas.
- Pelajaran kedua: judul kita masih judul brief (`Sum up 23 November's world news in one image`), bukan nama karya + angka.
- Kelemahan teknis: tanpa hero image (hanya ikon), tipografi generik (satu sans), blok brief terlalu kecil.

## 2026-11-25 · frontpage uji v2 → v3 (karya sendiri, 35 cerita)
- Rubrik 6 kriteria v2: Komposisi 9 · Warna 8 · Teknik 8 · Kreativitas 6 · Emosi 6 · Pesan 9 = **7,5/10**.
- Kelemahan: tidak ada elemen visual di butir grid (mata hanya membaca teks), IN BRIEF 17 px terlalu kecil.
- Iterasi V3 (ubah dua hal sekaligus karena satu paket keterbacaan): glyph 40×40 berlabel bidang di kiri setiap
  judul grid + IN BRIEF 18 px dengan garis pemisah tipis.
- Hasil terukur: kepadatan tepi **15,1% → 16,23%**, berkas 245 → 259 KB, palet tetap 5 warna signifikan.
- Pelajaran: **menambah penanda visual kecil (glyph 40 px) menaikkan kepadatan tanpa merusak grid**;
  naikkan ukuran font bagian paling kecil sebelum menambah cerita lagi, karena titik terlemah selalu bagian terkecil.

## 2026-11-25 · best-cooking-game (entri kita, tidak masuk peringkat)
- Judul kita `Make the best cooking game` = judul brief.
- Pemenang: `ROLLING BOIL: cook Vietnamese dishes in a dining-car galley racing the sunset` (189 char) — nama karya kapital + spesifikasi berangka.
- Pelajaran: untuk games/program-v1, judul **panjang berisi spec** menang; untuk mini one-line tetap 3–6 kata.

## 2026-11-30 · frontpage uji v3 → v4 (karya sendiri, 35 cerita · 18 region · 11 bidang)
- AMATI (fakta, tanpa tafsir): 1600×2200 · masthead (label 22 px, tanggal serif 66 px, hitungan 26 px) ·
  hero (label 20 px, judul 48 px maks 2 baris, isi 24 px maks 3) · panel ilustrasi dot-matrix 430×300 di
  kanan-atas (x 1118–1548, y 214–514) · grid 3×6 kartu 232 px (glyph 40 px, judul 24 px, isi 17 px) ·
  IN BRIEF 2 kolom 18 px · footer 16 px. Palet 6 warna signifikan · gelap 4,5% · terang 87,8% ·
  kepadatan tepi 16,23% · 259.193 B.
- BEDAH: focal point = tanggal serif; alur tanggal → judul hero → grid → brief. Panel ilustrasi **tidak
  mengikat** blok teks: teks hero ditulis dengan lebar tetap 1436 px sementara panel mulai di x 1118.
- TEMUAN KERAS (diukur, bukan kesan): tinta NETRAL (piksel gelap tak berwarna) di dalam bbox panel =
  **4.289 px ≈ 5,3%** → judul/isi hero tercetak DI ATAS titik ilustrasi. Akar: `lebar = W-2*MARGIN-60 = 1436`
  tidak pernah dikurangi lebar panel 430.
- RUBRIK 6 (v3): Komposisi 8 · Warna 8 · Teknik 7 · Kreativitas 6 · Emosi 6 · Pesan 9 → total 7,5/10.
  Rubrik 10: **40/50** (keterbacaan 2/5 · ilustrasi 2/5 · grid 3/5).
- ITERASI (SATU variabel): lebar kolom teks hero 1436 → 1016 px, rumus
  `(W-MARGIN-panel_w) - (MARGIN+26) - 24`. Tak ada variabel lain disentuh: bbox selisih piksel
  (78,257)–(1375,431) hanya area hero. Skrip: `gen/buat_frontpage_v4.py` → `gen/entry-v4.png`.
- HASIL TERUKUR: tinta netral di panel **4.289 → 0 px** · titik aksen ilustrasi 1.603 → 1.708 px (gambar utuh) ·
  kepadatan tepi 16,23% → 16,24% · berkas 259.193 → 257.823 B · judul tetap 2 baris, isi 1 → 2 baris dengan
  `" ".join(baris) == teks` (tidak terpotong). Rubrik 10: 40 → **43/50** (keterbacaan 2→3, grid 3→5);
  rubrik 6 tetap 7,5 karena rumusnya = rata-rata Emosi+Pesan (craft tidak masuk total).
- PELAJARAN PAKAI-ULANG: **lebar kolom teks dihitung dari batas elemen lain, bukan dari margin halaman** —
  bila teks & ilustrasi berbagi baris: `lebar = tepi_ilustrasi - x_teks - gutter`. Verifikasinya piksel:
  tinta netral di dalam bbox ilustrasi harus 0; ≠ 0 = cacat, bukan "rapi".
- PELAJARAN KEDUA: setiap kali kolom berubah, cek `maks` baris (`" ".join(bungkus(...)) == teks`),
  karena `maks` memotong senyap dan itu cacat pertama yang dilihat penilai.
- Sisa kelemahan (belum diubah — satu variabel per iterasi): font terkecil 14 px (lokasi grid) = 2,6 px di
  300 px; IN BRIEF 18 px = 3,4 px; headline brief > ~90 char terpotong di `maks=2`.

## 2026-11-30 · DNA_STYLE frontpage kelas 1600×2200 (diekstrak dari v3/v4)
```json
{"palet":["#FFFFFF","#111111","#6B7280","#B02A20","#107A47","#1D4EA0"],"value_contrast":"high",
 "light":{"source":"none","quality":"flat","drama":"none"},"brushwork":"vector",
 "composition":"grid","mood":"clinical",
 "subject_preference":["wire news bertanggal","lintas region","lintas bidang"],
 "signature_details":["hitungan N/M/K di masthead DAN di pita panel","bar 46×6 + glyph 40 px per kartu",
                      "rule hitam 2–6 px sebagai pemisah lapis","brief 2 kolom bergaris hairline"],
 "avoided_elements":["elipsis","ikon dekoratif yang jadi bintik di 300 px","kata hype","teks di atas ilustrasi"]}
```
- MASTER STUDY (subjek BARU: Senin 30 November 2026 — bukan menyalin 26 Nov): "Grid 4 lapis: masthead
  THE WORLD FRONTPAGE 22 px + 'MONDAY 30 NOVEMBER 2026' serif 66 px + hitungan merah 26 px; hero 1 cerita
  (judul sans-bold 48 px ≤2 baris, kolom teks berhenti 24 px sebelum panel 430×300); grid 3×6 kartu 232 px
  (bar kategori 46×6, glyph 40 px dua huruf, judul 24 px ≤3 baris, isi 17 px ≤3 baris); IN BRIEF 2 kolom
  18 px ≤2 baris; kertas #FFFFFF, tinta #111111, muted #6B7280, aksen merah #B02A20; angka di masthead
  dihitung dari data." Yang ditiru = parameter (grid, ukuran, rasio, hex), bukan isi berita.
- PARAMETER FLIP (seed 20261130, 3 elemen): **palet → duotone #1F2A44 + #C9553D di atas #FAF7F0 (kategori
  jadi bentuk, bukan warna)** · **cahaya → bayangan keras satu arah 6 px pada panel** · **komposisi → panel
  KIRI, kolom teks KANAN (cermin)**. Perkiraan efek: duotone memangkas 6 warna signifikan → 2–3 (kontras
  teks naik, pembeda kategori hilang) sehingga kepadatan tepi turun ±0,5–1,0 pp; bayangan 6 px di 300 px
  jadi garis gelap ~1 px yang bisa terbaca sebagai cacat registrasi (persen gelap +0,2–0,4 pp); komposisi
  cermin memindahkan titik masuk mata ke grafik dan menurunkan prioritas judul hero (hierarki turun 1 lapis).
- SPACED REPETITION: tiga blok 2026-11-25 berumur 5 hari → jatuh tempo H+7 pada **2 Des 2026** ⇒ **ulang
  minggu ini** (v2→v3 frontpage + judul ber-spec). Pelajaran hari ini diulang **1 Des** (H+1), lalu H+3/H+7.

## 2026-12-07 · entry-v3.png (kritik status) → entry-v5/v6 (satu variabel: pitch grid)
- AMATI (terukur): 1600×2200 · putih 77,5% · gelap 4,5% · terang 87,8% · kepadatan tepi 16,23% · 259.193 B ·
  1 hero + grid 3×6 (18 kartu) + IN BRIEF 2 kolom · JSON berisi **35 cerita / 18 region / 11 bidang**.
- TEMUAN KERAS #1: tinta NETRAL di dalam bbox panel ilustrasi (x 1118–1548, y 214–514) = **4.332 px** →
  judul+dek hero tercetak DI ATAS titik ilustrasi. Akar: `lebar = W-2*MARGIN-60 = 1436` tak pernah dikurangi
  lebar panel 430. v4 sudah memperbaikinya → **0 px** (diverifikasi ulang hari ini).
- TEMUAN KERAS #2 (BARU, tidak tercatat di pelajaran 30 Nov): halaman **kehilangan 10 dari 16 item IN BRIEF**.
  Geometri: brief mulai y 2018, pitch 66, footer 2126 → hanya 1,6 baris yang muat; 8 baris butuh 582 px,
  tersedia 108 px. Yang benar-benar bertinta cuma **6 item** (dikonfirmasi vision + hitung piksel per baris).
  Konsekuensi: masthead mencetak **"35 DATED STORIES"** padahal halaman menampilkan **25** ⇒ angka di judul
  dibantah oleh halamannya sendiri (kriteria "jujur" + "setiap kata di judul terbukti di gambar").
- ANGGARAN VERTIKAL (rumus yang wajib dipakai sebelum render):
  `tersedia_brief = H - 74(footer) - (214 masthead + 330 hero + 6*pitch_grid + 60 kepala brief)`.
  Dengan pitch 232 → 108 px (butuh 582). Pitch maks agar 16 brief muat = **165**; tinggi konten kartu
  terukur = **189 px** ⇒ tidak ada pitch yang memenuhi keduanya: halaman kelebihan kapasitas **398 px**.
- RUBRIK 6 (v3): Komposisi 7 · Warna/Value 8 · Teknik 5 · Kreativitas 6 · Emosi 5 · Pesan 6 →
  total = rata-rata(Emosi, Pesan) = **5,5/10**. Rubrik 10 = **35/50** (keterbacaan 2 · gambar 2 · grid 3 ·
  kesesuaian judul 2). Vonis: di bawah ambang 40 ⇒ jangan kirim.
- ITERASI (SATU variabel): `PITCH = 164` (tinggi baris grid 232 → 164), dua literal 232 diganti satu konstanta;
  `diff` membuktikan tak ada baris lain berubah (`gen/buat_frontpage_v5.py` dari v3, `buat_frontpage_v6.py` dari v4).
- HASIL TERUKUR v5 (v3+pitch): item brief bertinta **6/16 → 16/16** · tinta di zona footer (y≥2126)
  **8.489 → 3.480 px** · kepadatan tepi **16,23 → 18,45%** · gelap 4,5 → 4,7% · terang 87,8 → 86,5% ·
  berkas 259.193 → **301.571 B** · tinta netral panel tetap 4.332 (v5 masih mewarisi cacat v3).
- HASIL v6 (v4+pitch, base yang benar): netral panel **0** · tepi 18,46% · 300.571 B · 16/16 brief ·
  footer bersih · hero utuh 2 baris di lebar 1016 (dihitung `" ".join(bungkus)==teks`). Biaya terukur:
  **1 dari 18 kartu** (kartu 8, baris 3 kolom 1) kontennya 189 px vs pitch 164 → tumpang **13 px** ke label
  baris berikutnya. Rubrik 10 v6 = **40/50** (tepat ambang).
- UJI 300 px (vision pada resize 300): tanggal terbaca · ~19 headline terbaca · tidak ada tabrakan ·
  IN BRIEF terlihat sampai footer · craft 8/10. TAPI vision **mengarang**: menyebut merek "THE WORLD IN BRIEF",
  "website URL", "page number" yang tidak ada di gambar ⇒ penilaian craft wajib dari crop + metrik piksel,
  bukan dari halaman penuh yang diperkecil.
- PELAJARAN PAKAI-ULANG #1: **angka di masthead dihitung dari yang DIRENDER, bukan dari panjang JSON.**
  `n = len(st)` benar sebagai data, tetapi salah sebagai klaim visual bila layout memotong. Hitung kapasitas:
  `kapasitas = 1 hero + baris_grid*kolom + floor((tersedia_brief)/pitch_brief)*kolom_brief`, lalu cetak angka itu.
- PELAJARAN PAKAI-ULANG #2: **setiap generator wajib punya uji "semua elemen bertinta"** — untuk tiap item,
  cek ada piksel <120 di kotak koordinatnya. Satu loop 16 baris ini menemukan 10 item hilang yang lolos dari
  dua kali review sebelumnya. Tambahkan ke gerbang sebelum render berikutnya.
- PELAJARAN PAKAI-ULANG #3: bila kebutuhan dua blok melebihi tinggi kanvas, **satu variabel tidak bisa
  menyelesaikan** — pilih variabel dengan kerusakan paling kecil dan UKUR kerusakannya (di sini: 1 kartu,
  13 px), jangan sebut "sudah muat" tanpa angka sisa.
- MASTER STUDY (subjek BARU: Senin 7 Desember 2026 — bukan 26 Nov): parameter yang ditiru dari DNA di atas =
  grid 4 lapis (masthead THE WORLD FRONTPAGE 22 px · tanggal serif 66 px · hitungan merah 26 px · rule 6 px) ·
  hero 1 cerita judul sans-bold 48 px ≤2 baris dengan **kolom teks 1016 px** (berhenti 24 px sebelum panel 430) ·
  grid 3×5 kartu (bar kategori 46×6, glyph 40 px, judul 24 px ≤3 baris, isi 17 px ≤2 baris) · IN BRIEF 2 kolom
  18 px · palet #FFFFFF/#111111/#6B7280/#B02A20 · **pitch grid 190 + brief 12 item** (bukan 16) karena
  dengan 18 kartu + 16 brief halaman terbukti kelebihan 398 px. Isi berita = peristiwa 7 Des, bukan salinan.
- PARAMETER FLIP (seed 20261207, 3 elemen acak: composition · brushwork · palet):
  (1) `composition grid → diagonal` — masthead tetap penuh, grid bergeser bertingkat; perkiraan kepadatan tepi
  **+1,5–2,5 pp** (garis diagonal lebih banyak) dan hierarki kehilangan 1 lapis bila hero ikut miring.
  (2) `brushwork vector → halftone/risograph` — blok warna jadi layar titik; perkiraan warna dominan 6 → **3–4**,
  tepi **+2–3 pp**, berkas **+15–30%**, risiko moiré di 300 px (craft turun).
  (3) `palet putih → gelap #0E1116 + tinta #F2F3F5 + aksen #4DA3FF/#FF6B5B` — perkiraan terang 87,8% → **~10%**,
  gelap 4,5% → **~65%**, kontras teks aman tetapi brief 18 px di latar gelap berisiko *halation* di 300 px.
- SPACED REPETITION (hari ini 7 Des): blok 25 Nov berumur **12 hari** → H+7 terlewat 5 hari, **ulang minggu ini**
  (kepadatan terhitung 10→35 cerita; glyph 40 px; judul ber-spec). Blok 30 Nov berumur **7 hari** → jatuh tempo
  **hari ini** (lebar kolom = tepi elemen lain; `" ".join(bungkus)==teks`; tinta netral panel = 0).
  Pelajaran hari ini dijadwalkan H+1 (8 Des), H+3 (10 Des), H+7 (14 Des), H+30 (6 Jan).

## 2026-12-14 · entry-v3.png (kritik status mingguan) → v7 (pitch grid) + v8 (lebar kolom hero)
- AMATI (terukur, dirender ulang): `buat_frontpage.py + berita-contoh.json` mereproduksi entry-v3.png **byte-identik**
  (sha256 61542c78…, 259.193 B). 1600×2200 · putih 77,5% · gelap 4,5% · terang 87,8% · kepadatan tepi 16,23% ·
  1 hero + grid 3×6 (18 kartu) + IN BRIEF 2 kolom · JSON 35 cerita / 18 region / 11 bidang.
- RUBRIK 6 (14 Des): Komposisi 7 · Warna/Value 8 · Teknik 5 · Kreativitas 6 · Emosi 5 · Pesan 6 →
  total = rata-rata(Emosi, Pesan) = **5,5/10**. Rubrik 10 = **35/50** → di bawah ambang 40 ⇒ jangan kirim.
- TEMUAN KERAS #1 (gerbang "semua elemen bertinta", `probe_ink2.py`): IN BRIEF **6/16** bertinta,
  **10 item DI LUAR KANVAS** (kotak baris 4–8 mulai y 2216 > H 2200) → masthead "35 DATED STORIES"
  dibantah halaman (25 tertinta). Akar kapasitas: `y_brief = 566 + 6·pitch + 6`; 8 baris brief butuh 556 px
  di bawahnya ⇒ pitch grid harus ≤ **166** sementara tinggi konten kartu = **213 px** ⇒ tiap baris kelebihan ≥ 47 px.
- ITERASI-A (SATU variabel: pitch grid 232 → 164; `buat_frontpage_v7.py`, diff = 2 baris): brief bertinta
  **6/16 → 16/16**, luar kanvas **10 → 0**, tepi **16,23 → 18,46%**, gelap 4,5 → 4,7, terang 87,8 → 86,5,
  berkas 259.193 → **301.571 B**. KERUSAKAN TERUKUR (`probe_tumpuk.py`): kartu tumpang **0/18 → 15/18**
  (≈732 px tinta badan di 14 px terakhir tiap kotak baris) ⇒ satu variabel MENUKAR cacat, bukan menghapusnya.
- ITERASI-B (SATU variabel: lebar kolom teks hero 1436 → 1016; `buat_frontpage_v8.py`): tinta netral di dalam
  bbox panel ilustrasi **4.384 → 0 px** (hero berhenti x 1094 < panel mulai 1118); tepi 16,23 → 16,24%;
  gelap/terang tak berubah; berkas 259.193 → **257.823 B**; judul hero tetap 2 baris & isi 2 baris UTUH
  (`" ".join(bungkus)==teks`, maks 2/3 tak terlampaui). Brief tetap 6/16 (variabel lain tak disentuh).
- PELAJARAN PAKAI-ULANG #1 (resolusi terhadap blok 30 Nov & 7 Des): "lebar kolom = tepi elemen lain − gutter"
  DAN "pitch grid dipotong agar brief muat" TIDAK boleh dipakai bersama di halaman ini — pitch ≤166 memunculkan
  tumpuk 15/18 kartu. Bila dua blok melebihi kanvas, ubah **JUMLAH item**, bukan pitch:
  `kapasitas = 1 hero + baris_grid·kolom + floor(tersedia_brief/pitch_brief)·kolom_brief`.
- PELAJARAN PAKAI-ULANG #2: probe "bertinta" WAJIB **memotong kotak ke batas kanvas**; `im.crop` di luar
  kanvas mengembalikan hitam dan menghasilkan tinta palsu **30.786 px** untuk item yang sebenarnya tidak tergambar
  ("16/16" palsu vs "6/16" nyata). Tandai kotak dengan tinggi/lebar terpotong < 5 px sebagai LUAR KANVAS.
- MASTER STUDY (subjek BARU: Senin 14 Desember 2026 — bukan 26 Nov): parameter DNA di atas dipakai dengan isi
  wire nyata hari itu: Gansu M5,8 gempa 39 tewas · G20 dibuka di Doral/Miami, Putin video, Xi–von der Leyen ·
  Iran klaim serang pusat drone AS di Ali Al Salem (Kuwait) · Serbia pabrik Prva Iskra Barič 14 tewas/1.700 luka ·
  Eisenkot PM Israel + penyelidikan 7 Okt · ledakan tambang Chinakuri (W. Bengal) ~40 terperangkap · Paus Leo XIV
  angkat 7 kardinal pertama · Hormuz: Iran klaim 5 tanker kena ranjau, US membantah · Zelensky: serangan Rusia
  6 region · Kanada–India CEPA · pemerintah Belgia jatuh soal anggaran · Bondi setahun pasca-penembakan.
  Yang ditiru = parameter (grid 4 lapis, ukuran, rasio, hex), bukan isi berita.
- PARAMETER FLIP (seed 20261214, 3 elemen: value_contrast · composition · light):
  (1) `value_contrast high → low` (tinta #333, rule #999, tanpa hitam) — perkiraan gelap 4,5% → ~1,5%,
  terang 87,8% → ~70%; keterbacaan brief 18 px di 300 px gagal (craft −1).
  (2) `composition grid → centered` (masthead+hero di tengah, grid 2 kolom × 9) — perkiraan tepi −3..4 pp,
  kolom lebih lebar ⇒ headline ≤2 baris ⇒ pitch bisa naik dan brief tetap muat; hierarki naik 1 lapis.
  (3) `light none → upper-left soft` (bayangan 0 → 4 px pada panel & strip kartu) — perkiraan gelap +0,3..0,5 pp,
  tepi +0,5..1,0 pp, berkas +5..8%; pada 300 px bayangan 4 px ≈ 1 px garis (risiko cacat registrasi).
- SPACED REPETITION (14 Des): blok **7 Des** berumur 7 hari → jatuh tempo H+7 = HARI INI ⇒ **ulang minggu ini**;
  blok **30 Nov** berumur 14 hari (H+30 jatuh 30 Des); blok **25 Nov** berumur 19 hari (H+7 terlewat, H+30 jatuh 25 Des).
  Pelajaran hari ini dijadwalkan H+1 (15 Des), H+3 (17 Des), H+7 (21 Des), H+30 (13 Jan).
