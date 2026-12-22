# 2k. news-image (seri harian $100): kriteria juri VERBATIM + batas teks-headline
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 2k. news-image (seri harian $100): kriteria juri VERBATIM + batas teks-headline


Kriteria juri (`RULES.txt`, verbatim, urut): (1) **satu hari & menyebut hari itu** — peristiwa spesifik hari itu
**dikenali dari gambarnya**, plus tanggal; gambar tanpa hari/berita atau tentang hari sebelum 13 Nov 2026 kalah;
(2) **seleksi & keluasan** — cerita paling berdampak, lintas region & bidang; (3) **terbaca** — penonton yang
melewatkan hari bisa tahu apa yang terjadi **dari gambar sendiri, tiap cerita jelas dari gambarnya** + label pendek,
tanpa kontradiksi/klaim palsu; (4) **faithful** — tanpa hype/spekulasi sebagai fakta; (5) **craft** — satu komposisi,
bersih, terbaca di ~300 px, tanpa smear/artefak/teks rusak. "Detail for its own sake does not count."

Rekam jejak sendiri (26 Nov 2026, satu bounty, 12 game per entri → SE ±1–2 pp):
25 cerita/4 region 94,13% · 25/9 **96,80%** · 32/8 95,94% · 37/13+panel 94,35% · 30/11 94,44% · 25/9 huruf besar 93,69%.
Rata-rata **94,89%**, rentang 93,69–96,80, semuanya `finalist: false`.

Setelah **gambar per cerita** masuk, angkanya bergerak: 15 cerita bergambar **96,57%** (W11/D0/L1) ·
37 cerita bergambar + 13 region + judul 164 karakter **97,14%**. Urutan yang bekerja: **gambar per cerita dulu,
lalu breadth (36–37 cerita), lalu judul berangka panjang** — bukan salah satunya saja, dan bukan menambah panel.

**Hukum yang lahir dari data itu:** jumlah cerita, jumlah region, ukuran huruf, panel, dan chip **tidak mengontrol
skor** — variasi 3 pp itu noise. Yang belum pernah kita berikan adalah yang diminta kriteria 1 & 3: **gambar per
cerita**. Enam versi kita semuanya grid headline teks; tidak ada satu pun yang bisa dikenali "dari gambarnya".
Jadi entri news berikutnya WAJIB: tiap cerita punya ilustrasi siluet 2-warna yang digambar kode (12 topik: strike,
oil, trade, politics, court, climate, economy, protest, health, tech, migration, culture), konsisten satu gaya,
dikenali dari siluet di 300 px; teks hanya label pendek + tanggal.

Aturan kerja: (a) uji satu perubahan KELAS per entri (ilustrasi, hierarki editorial, peta), bukan gradasi font;
(b) berhenti mengirim bila 3 entri berturut berada dalam pita noise yang sama — itu bukan kegagalan karya,
tapi tanda ambang bounty berada di luar jangkauan parameter kita; (c) jangan pernah menyebut "lebih baik dari rank 1-5"
sebelum ada angka yang membuktikan;
(d) **jangan menukar ruang headline demi elemen baru** pada tata letak yang sudah 97+: mengecilkan headline 11→9 px
agar label 14 px muat menurunkan skor **2,00 poin** (97,14 → 95,14) walaupun labelnya sendiri terbaca — juri menilai
halaman, bukan elemen. Kalau butuh tempat, ambil dari padding atau tambah tinggi kartu, jangan dari headline;
(e) **setiap kata di judul harus bisa dibuktikan dari data**. Menulis "dated stories" padahal 0 dari 31 cerita
punya field tanggal adalah cacat yang lolos sampai ke entri. Sebelum kirim, hitung dari `gen/berita.json`:
`dated` = jumlah field tanggal == jumlah cerita · `drawn` = jumlah ikon == jumlah cerita · `fitted` = ada uji
out-of-sample yang tercetak. Klaim yang tidak bisa dihitung dari berkas = hapus dari judul.
(f) **jangan iterasi satu langkah bila bukti sudah menunjuk format juara** — operator menegur pola "v16 → v17"
yang hanya menambah 1,79 pp sambil memakan slot: begitu artefak juara dinilai, salin **strukturnya utuh**, lalu
tambahkan satu hal yang juara tidak punya. Tangga nyata satu bounty (27 Nov 2026): 36 kartu seragam **95,42%** →
12 kartu + briefs + peta **97,21%** → lead + 8 kartu berfoto + 27 briefs + peta + ticker + date check **97,90%**
(rank 230–261/4.490) vs juara **98,74%**. Arah sebaliknya sudah diukur dan gagal: memangkas isi demi teks besar
(23 cerita = 1 lead + 6 kartu + 16 briefs, briefs 12 px, foto 314×150) memberi **97,01%** dan rank
**1.220–1.307** — **−0,89 pp / −990 posisi** dari basis. Jadi breadth tidak boleh ditukar dengan keterbacaan:
pertahankan jumlah cerita/foto basis yang menang, lalu tambahkan elemen juara di atasnya. Format juara boleh ditiru sebagai **daftar elemen**, bukan sebagai tata letak: 13 kartu ber-ringkasan
(1–2 kalimat) + 25–38 briefs bernomor 1..N + ticker "first filed per region" + date check.
**Sidebar "THE DAY IN NUMBERS" JANGAN dibawa ke tata letak berfoto.** Juara memakainya karena kartu mereka
tanpa foto dan lega; di halaman kita kolom 194 px menyusutkan kartu 236→185 px dan skornya jatuh ke **96,72%
(−1,18 pp dari v18)**; mengulang sidebar di atas basis v18 (kartu 182 px) mengulang kesalahan yang sama.
Aturan: **jangan menambah panel yang memakan lebar kartu** — kalau sebuah elemen butuh tempat, ambil dari padding
atau kaki halaman; kalau tetap tidak muat, buang elemennya, bukan mengecilkan kartu.

**Struktur juara = DUA TINGKAT, bukan N kartu seragam.** Juara seri harian (dua hari berturut, 86–87% di kolam
18–21 ribu) memakai **3 hero besar berisi peta/grafik** (lintasan misil, grafik pasar, jalur siklon) lalu
**10–12 kartu kecil ber-ikon** + tag status, bukan 13 kartu sama besar. Kita gagal justru karena memaksa seragam:
13 kartu 235 px tidak muat, 4 kartu baris terakhir harus dipendekkan ke 100 px, dan skornya **97,47%
(−0,49 pp dari basis 97,96)**. Aturan yang lahir: **kartu kecil boleh ≥150 px bila hierarkinya jelas (di bawah hero);
kartu SERAGAM tidak boleh di bawah 235 px.** Kalau tidak muat, turunkan jumlah kartu atau buat hierarki — jangan
menyeragamkan semuanya dengan memendekkan sebagian.

**Elemen yang menang dibayar dari TINGGI, bukan LEBAR.** Strip angka horizontal `THE DAY IN NUMBERS` (tinggi ≤64 px,
5–6 angka ≥21 px, tiap angka menyebut nomor cerita sumbernya) dipasang di bawah lead, dibayar dari lead (−22…−40 px,
foto lead tetap ≥520 px) + padding briefs — kartu tetap 236 px. Hasil terukur satu hari, satu bounty: v18 97,90 →
v22 (WHY per kartu + tag region berwarna + foto master, **tanpa** strip) **97,41** → v23 (v22 + strip) **97,96%
(rank 345–413/7.071)**; sidebar kolom 96,72–97,08. Jadi kenaikan dibawa oleh **strip angka**, bukan prosa WHY:
jangan kirim WHY/warna tanpa strip, dan jangan pernah membayar elemen baru dengan lebar kartu.
(g) **foto wire ada di feed dan itu keunggulan yang juara tidak pakai**: `media:content` (Guardian 270, NYT 106),
`<enclosure>`, atau URL `.jpg/.png` (BBC 31) per tarikan. Simpan `gambar` di kandidat, unduh ke `gen/foto/`,
tempel dengan kredit 7 px — juara news-image menulis sendiri "scenes are drawn illustrations, not photographs".
(h) **renderer dulu, main.py kemudian**: `main.py` hanya menyalin `gen/entry.png` → `out/`; mengubah
`tools/renderNN.py` lalu menjalankan `main.py` saja tidak mengubah gambar. Urutan benar:
`python3 tools/renderNN.py && python3 main.py`, lalu ukur sha/bytes untuk membuktikan gambarnya berubah.
Catatan yang sama berlaku pada `verify-page.py`/`render-screenshots.py`: keduanya menyajikan `out/` lewat server
statis, jadi server lama di port yang sama bisa menyajikan build sebelumnya — hentikan lewat PID, bukan `pkill -f`.

(i) **skor identik di dua entri berbeda = dinding kelas, bukan kebetulan.** Dua entri yang hanya berbeda satu
angka tambahan dan satu foto master diganti menerima skor **sama sampai 4 desimal**, sementara rank bergeser
hanya karena kolam bertambah. Artinya juri menilai kelas isi, bukan detail: kalau satu variasi tidak menggerakkan
angka sama sekali, berhenti memakai slot untuk variasi kecil. Slot berikutnya hanya layak untuk perubahan KELAS
(jumlah kartu berfoto, hierarki editorial, atau menghapus keunggulan sendiri seperti foto), atau tidak dipakai.

(j) **Menyamai METRIK juara bukan menyamai skor juara.** Entri yang dibuat agar angka ukurnya masuk rentang juara
(warna unik 2.941, gelap 17,2%, krem 68,9%, 13 kartu besar) justru **−2,79 poin** dari basis 29-cerita
(95,37 vs 98,17), sementara entri lain yang tetap menang adalah yang paling LENGKAP — juri membaca kelengkapan dan
keterbacaan, bukan statistik visual. Alat ukur kita (`ukur.py`: warna_unik, gelap, krem, baris_teks, kontras) hanya
sah dipakai sebagai **detektor anomali** (mis. halaman tiba-tiba kehilangan tinta), bukan sebagai target yang dikejar;
"metrik kita sudah di rentang juara" bukan bukti apa pun tentang skor.

Konsekuensinya untuk arah revisi: tambah nilai dengan **menulis ulang elemen yang SUDAH ada** sehingga cara halaman
dibaca berubah (bar region jadi indeks yang bisa dijumlahkan: +0,33 · dek satu baris berisi aritmetika hari: +0,13),
bukan dengan menambah blok baru (panel angka di ruang kosong: −0,58 · blok yang memakan tinggi kartu: ≈−1,2 ·
sidebar yang memakan lebar kartu: −1,18). Satu lever yang masih terbuka dan **belum terbukti**: memperbesar tipe
di dalam ruang vertikal yang sama (tanggal +22% tinta, judul lead +14%) — kirim hanya sebagai uji satu-kelas dan
bandingkan dengan basis sebelum memakai slot berikutnya; jangan campur dengan perubahan lain supaya hasilnya terbaca.

