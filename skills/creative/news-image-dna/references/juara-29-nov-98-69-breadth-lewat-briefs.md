## Juara 29 Nov (98,69%): breadth lewat BRIEFS, bukan menambah kartu

Dibedah dari artefak juara hari itu (kita 97,71% = rank 620 dari 7.212 ber-skor; juara 98,69, lalu 98,64 / 98,60 / 98,60 /
98,54 — jarak 0,98 poin):

```
47 cerita = 3 HERO besar di baris atas + 12 kartu kecil grid 4 kolom + 32–33 brief satu baris 3 kolom
pita angka 7 item di BILAH GELAP (bukan teks biasa) · timeline UTC 6–8 stamp
BAR INDEKS REGION berwarna (sebaran cerita per kawasan, berlabel)   ← belum pernah kita pakai
peta "WHERE IT HAPPENED" + footer DATE CHECK + KOTAK CORRECTIONS   ← corrections belum pernah kita pakai
semua ilustrasi vektor datar, tanpa foto · tag status di setiap kartu (CONFIRMED/CLAIM/REPORTED/OFFICIAL)
tagline header = hitungan ("47 dated stories · 12 regions · 23 fields")
```

Klarifikasi penting terhadap aturan "breadth bukan pengungkit": juara TIDAK menambah kartu besar — ia menambah **brief
satu baris**. Tiga hero + 12 kartu kecil (hierarki dua tingkat) memberi ruang untuk 33 brief tanpa memotong tinggi kartu.
Jadi angka 47 cerita dicapai dengan **memindahkan breadth ke brief**, bukan dengan memaksa grid kartu yang lebih padat.
Larangan lama tetap berlaku: jangan menambah kartu/cerita dengan memotong tinggi kartu di bawah 235 px.

### Hasil terukur dari menambal juara 29 Nov (angka server, bukan kesan)

```
v1  29 cerita, 12 kartu bergambar, hero ilustrasi, footer 6,4 px      97,7084%  rank 650/7.524
v2  47 cerita (3 hero + 12 kartu + 33 brief), ribbon 7 angka berlabel  97,6612%  rank 731
v3  v1 + bar region + corrections TAPI hero ditukar gambar prosedural
    dan huruf footer dikecilkan                                       96,3141%  rank 3.690
v4  v1 utuh + bar indeks region + kotak CORRECTIONS dua baris         98,0407%  rank 225/7.524
v5  v4 + 12 kartu diganti ilustrasi AI (warna 1.882→3.331, gelap 30,2→23,4)   97,7490%
v6  v4 + satu baris "day's arc" di masthead (satu-satunya piksel berubah:
    bbox 726,41–996,52 · gate 52/52 · 0 spill)                                97,9941%
v7  v4 + TEKS DEK yang sudah ada satu baris diisi aritmetika hari
    (n cerita sebelum 12:00 UTC + jam cerita pemilik stamp terakhir)          98,1660%  rank 144/7.692  ← puncak
v8  v7 + 2 cerita ditukar demi 2 region baru (29 cerita tetap)                97,2946%  (−0,87)
- v9  v7 + JUDUL LEAD diganti (≤64 char, satu baris 25 px, bbox hanya kotak
    judul)                                                                    97,7117%  (−0,45, di dalam 1 SE)
v10 v7 + strip 6 ANGKA hari-itu di celah kosong terukur (6.482 piksel,
    100% di dalam kotak, baris luar byte-identik, gate 52/53)                 97,5909%  (−0,58)  ← ornamen gagal
v11 v7 + bar region DITULIS ULANG jadi indeks berangka (jumlah per kawasan;
    piksel berubah 11.626, bbox hanya baris bar 27,149–996,160)                97,6082%  (−0,56)  ← angka di elemen lama gagal
v12 v7 + repaint total mengejar "gelap ≤18 %" → 8 kartu gelap hilang,
    krem 5→11, hitungan gate jatuh 52→49 dan 57→51                            TIDAK DIKIRIM — gate menolak desainnya
v13 v12 dengan ritme dipulihkan + aksen, TAPI bar berangka v11 dipasang lagi
    (karena gate lama menuntutnya)                                            TIDAK DIKIRIM — ditolak sebelum submit
v14 v7 + lift tinta pita BUKAN-kartu (gelap 30,2→28,8) + aksen, bar tetap
    nama, ritme utuh, gate 52/53 & 55/55                                      97,5001%  (−0,67)  ← repaint yang "benar" pun gagal
v15 KOMPOSISI BARU ala juara: 13 kartu besar (8 gelap/5 krem), briefs 16,
    peta berpin, ticker UTC, grafik digambar sendiri — mengisi SEMUA rentang
    metrik juara (warna 2.941 · gelap 17,2 % · krem 68,9 % · kontras 88,1)     95,3746%  (−2,79)  ← metrik juara, skor jauh di bawah
v16 v7 utuh + tipe DIPERBESAR ke atas: tanggal +22 %, judul lead +14 %,
    tumbuh ke ruang vertikal kosong, 0 elemen bergeser (gate 50/51 = baseline
    v7, 4 build byte-identik, baris 798→804, kontras 91,6→91,7)              97,9997%  (−0,17)
v17 v7 + EKOR baris hitung ditulis ulang jadi aritmetika ("ALL FROM SUNDAY
    29 NOV" → "13 DRAWN · 16 BRIEFED", panjang 21 char sama, bbox 653,2–997,14)  97,3507%  (−0,82)
v18B v7 + baris kunci peta diberi materi baru TERVERIFIKASI (impor data29:
    8 wires, 29 kredit; bbox 331,766–592,776, gate 50/51, 0 spill)            97,3773%  (−0,79)
A   v7 DIKIRIM ULANG byte-identik (sha 9dc7398d…, bbox vs v7 = None)         98,1660%  = sama persis (12W/0L)
```

**Metrik juara BUKAN sasaran — menirunya bisa kehilangan 2,79 poin.** v15 menghabiskan satu sesi untuk meniru
bentuk juara (13 kartu, 8 gelap, grafik digambar, ticker, peta berpin) dan menembak angka `ukur.py` tepat ke
rentang juara — semuanya masuk — tetapi mencetak **95,3746** vs v7 **98,1660**: kemunduran terbesar kedua yang
pernah kita bayar, dan yang paling menyesatkan karena semua dashboard metrik hijau. Sebabnya sederhana: juri
membaca **berapa banyak halaman itu bisa dibaca** (29 cerita di v7 vs 13 di v15); 13 kartu besar tampak lebih
"dirancang" tetapi memuat kurang dari separuh isi. Aturan turunan: (a) `ukur.py` hanya dipakai sebagai ALARM
(nilai di luar rentang = curiga), tidak pernah sebagai target yang dikejar; (b) jumlah cerita terbaca adalah
invarian yang tidak boleh turun, bahkan bila grid jadi lebih indah; (c) meniru struktur juara di bounty yang
sedang berjalan tetap wajib diukur — bentuk juara dibangun di atas data yang berbeda, dan pada data kita bentuk
itu memaksa pengurangan isi.
```

Catatan: v7 tetap `final` setelah v10 turun — kunci ulang dengan `makefun final <slug> <id_v7>` SEGERA setelah skor
entri baru terbaca lebih rendah; Force_Last berarti entri terbaru yang dihitung sampai kau memilih yang lain.

Kesimpulan yang bisa dipakai langsung:

- **Aturan induk, terbukti tiga kali: informasi boleh ditambah/diubah HANYA bila geometri tidak bergeser.** v4 dan v7 menang
dengan mengisi ruang yang SUDAH ada (pita untuk bar region, footer untuk koreksi, dek satu baris untuk aritmetika hari).
v6 kalah 0,047 karena menambah BARIS (masthead tumbuh, semua di bawahnya turun). v3 dan v5 kalah 1,40 / 0,29 karena
mengubah sistem gambar dan ukuran huruf. Sebelum mengirim, buktikan dengan `ImageChops.difference(v_lama, v_baru).getbbox()`
bahwa piksel yang berubah hanya di kotak elemen yang kau isi; kalau bbox menyentuh blok lain, jangan kirim.

**TAPI geometri-diam saja TIDAK cukup — isinya harus lapisan baca, bukan ornamen.** v10 memenuhi semua syarat
geometri (celah diukur dulu, 6.482 piksel berubah 100 % di dalam kotak, semua baris di luar kotak byte-identik,
gate 52/53) dan tetap mencetak **−0,58**. Bedanya dengan v4/v7: bar region adalah **lapisan navigasi** (membaca
sebaran kawasan) dan dek adalah **ringkasan hari** (halaman menyatakan dirinya); strip enam angka kecil di sudut
hanya hiasan — ia tidak mengubah cara halaman dibaca. Aturan: satu tambahan hanya dibayar bila ia mengubah cara
pembaca memindai halaman (indeks/navigasi, ringkasan, koreksi), bukan bila ia menambah butir data di tempat kosong.
Uji sebelum kirim: "blok ini mengubah urutan baca, atau hanya mengisi ruang?" — kalau yang kedua, jangan kirim.

**Dan lapisan navigasi itu harus tetap LABEL, bukan hitungan.** Menulis ulang bar region yang sudah ada menjadi
indeks berangka ("ASIA 8 · EUROPE 7 · … — 29 cerita · 8 wire · first 02:00 · last 15:51") memenuhi semua syarat
geometri — 11.626 piksel berubah, bbox hanya baris bar (27,149–996,160), gate 52/53 — dan tetap mencetak
**97,6082 % (−0,56)**. Mekanismenya: bar berlabel membiarkan mata MEMILIH kawasan, bar berangka memaksa mata
MENJUMLAHKAN di tempat yang seharusnya dipakai memilih. Jadi hierarki tuasnya tiga tingkat, bukan dua:
(1) lapisan SEMANTIK tanpa hitungan (bar label, kotak koreksi, dek ringkasan) = menang;
(2) hitungan apa pun — di ruang kosong maupun di elemen lama = kalah (v10 −0,58, v11 −0,56);
(3) perubahan isi/gambar/ukuran huruf = kalah paling mahal (v3 −1,85, v8 −0,87).

**Gerbang harus berasal dari versi PUNCAK, bukan dari versi yang kalah.** Gate yang ditulis saat menguji sebuah
percobaan akan menuntut ciri percobaan itu selamanya: baris `index bar frame is the stories' frame` ditulis untuk
v11 (bar berangka, −0,56) dan sesudahnya memaksa sesi berikutnya memasang kembali bar berangka itu di atas versi
puncak — pekerjaan tampak "lolos 52/53 & 55/55" padahal mengulang kerugian yang sudah terukur. Sebelum memakai gate
untuk memutuskan kirim, periksa asal tiap barisnya: baris yang tidak berlaku pada versi puncak harus dibuang atau
dibalik jadi larangan (`bar holds names only`: tidak boleh ada digit di bar). Gate yang salah arah lebih berbahaya
daripada tidak punya gate, karena ia memberi izin sambil merusak.

**Cara mencari celah yang boleh diisi (urutannya, bukan selera):** (1) pulihkan versi puncak byte-identik dan buktikan
sha `entry.png` sama; (2) ukur dulu — cetak setiap pita layout (y-awal, tinggi, isi) lalu daftar kotak **≥40×14 px**
yang tidak memuat tinta dan berada di dalam margin; (3) pilih SATU kotak yang bisa memuat **lapisan baca** (indeks/navigasi, ringkasan hari,
koreksi) — bukan angka lepas, bukan label, bukan hiasan; (4) tempatkan blok supaya seluruhnya di dalam kotak itu
(toleransi ~1 px), lalu diff piksel dan tuntut **100% piksel berubah berada di dalam kotak**; kalau meleset,
kecilkan bloknya, jangan menggeser layout; (5) setiap angka yang dicetak harus punya frasa sumber di cerita yang sudah
ada di halaman, dan cek itu ditambahkan ke gate. Tanpa langkah pengukuran ini, "menambah fakta" hampir selalu berarti
menambah baris — dan menambah baris sudah terbukti kalah (v6 −0,047, masthead tumbuh 8 px).
- **Menukar ISI cerita bukan pengungkit — bisa mahal.** Mengganti dua cerita terlemah dengan dua cerita dari region yang
belum terwakili (29 cerita tetap, tata letak diam) mencetak **−0,87**: juri menghargai kekuatan tiap cerita lebih dari
jumlah region yang dinamai. Jangan mengulangi "kejar 12 region" dengan mengorbankan cerita; kalau ingin menambah region,
tambah cerita — dan itu sudah terbukti turun juga.
- **Mengubah KALIMAT di kotak yang sudah ada = nol.** Judul lead ditulis ulang agar menyebut nama hari + peristiwa khas
(kriteria 1 rubrik) dengan lebar ≤ lama: **−0,45 dengan selisih di dalam satu standard error** (v9 dev rate 0,977117 se
0,005167 vs v7 0,981660 se 0,004436; interval 90% tumpang tindih). Artinya perbaikan kata tidak terbaca oleh juri; yang
dibaca adalah blok informasi yang ADA/TIDAK ADA. Berhenti mengiterasi prosa setelah struktur informasi lengkap.
- **Rentang derau halaman ini ±0,3–0,5 poin.** Setelah plafon dekat, selisih sekecil itu bukan umpan balik; sembilan entri
bergerak di 96,31–98,17 dengan puncak di v7. Kunci `final` pada skor tertinggi dan simpan kuota.

- **Menambah informasi tanpa menyentuh tata letak menaikkan; menambah cerita tidak.** Bar region + corrections pada
  kerangka v1 = **+0,33 poin, rank 650 → 225**. Sebaliknya 29 → 47 cerita (struktur juara ditiru) = **−0,05**.
  Breadth tetap bukan pengungkit walau juara memamerkannya.
- **Dua larangan keras, masing-masing terukur −1,4 poin gabungan:** mengganti ilustrasi hero dengan gambar prosedural,
  dan mengecilkan huruf footer (6,4 → 5,9 / 5,8 → 5,5 / 6,2 → 5,4 px). Kalau butuh ruang 14–20 px, ambil dari
  padding dan jumlah brief — bukan dari tinggi hero atau ukuran huruf.
- **Kekayaan warna BUKAN pengungkit — sudah diuji dan gugur.** `ukur.py` menunjukkan juara 2.940–8.360 warna unik vs kita
  1.880, jadi hipotesisnya wajar; hasilnya: gradien di atas simbol hanya +54 warna (juri: *pixel-identical*), dan
  mengganti 12 simbol kartu dengan 12 ilustrasi Seedream (warna 3.331, gelap 23,4) mencetak **97,7490% — turun 0,29**
  dari 98,04. Mekanismenya: halaman jadi dua sistem gambar bercampur (ilustrasi realistis di kartu, vektor di peta dan
  lead) dan berkas naik ke 1.029.786 B, hanya 18 KB di bawah cap 1 MiB. Jangan ulangi jalur "ganti jenis ilustrasi"
  untuk menaikkan warna; kalau warna memang jadi hipotesis, ubah SELURUH sistem gambar serentak, bukan 12 kartu saja.
- **Ukur, jangan menebak:** `ukur.py` (warna_unik/gelap/krem/baris/kontras) dan adu head-to-head terhadap artefak
  nyata; juri tiruan tunggal pernah memilih v3 (85) di atas v1 (78) padahal server menilai v3 lebih rendah 1,4 poin.
  Resep: skill `earn-makefun`, bagian **d5** (metrik juri & tiru kuantitatif).
- **Pita derau ±0,3 poin di halaman ini — jangan baca 0,05 sebagai kemunduran.** Enam entri bergerak di 97,66–98,04
  dengan puncak di tengah; v6 yang hanya menambah SATU baris teks (bbox 270×11 px, halaman lain byte-identik, gate
  52/52 tanpa satu piksel bergeser) tetap mencetak −0,047. Artinya setelah plafon dekat, selisih sekecil itu bukan
  umpan balik yang bisa dipakai memilih arah: berhenti mengiterasi, kunci `final` pada skor tertinggi, dan simpan kuota
  untuk bounty lain. Yang masih layak dicoba hanya perubahan KELAS (kerangka blok), dan itu sudah terbukti berisiko
  (v2 −0,05, v3 −1,40).

## Peta: pin hanya untuk cerita BESAR, bukan satu pin per cerita

Dua artefak pemuncak pada bounty news harian yang sama memakai **15 pin** untuk 46 cerita: peta memuat kartu/lead saja,
sisanya diserahkan ke daftar brief. Halaman kita memakai **29 pin untuk 29 cerita** — semua cerita dapat pin, jarak antar-pin
menyusut sampai ambang (±9 px) dan peta jadi titik-titik yang tidak bisa dibaca. Aturan: **jumlah pin = jumlah kartu (- 1),
bukan jumlah cerita**; kalau pin sudah 1:1 dengan cerita, peta berhenti jadi alat navigasi dan hanya jadi kepadatan.
Konsekuensi: header yang mengklaim "N dated stories" tetap boleh, tetapi yang menanggung breadth adalah briefs, bukan pin.

## Skor IDENTIK dari versi berbeda = juri menilai KELAS PEMBACAAN, bukan detail

**Kirim ulang halaman yang byte-identik = skor kembali persis sama.** v7 dikirim ulang tanpa satu piksel berubah
(sha `9dc7398d…`, `bbox == None`) dan mencetak **98,1660 % lagi, 12 menang / 0 kalah** — sama sampai digit terakhir
dengan kiriman aslinya. Itu membuat "A = salinan byte-identik versi puncak" menjadi **asuransi gratis**, bukan judi:
kalau versi B turun, mengirim A mengembalikan skor terbaik tanpa risiko baru. Konsekuensi praktis untuk percobaan
berisiko: simpan PNG versi puncak (`git show <commit>:entry.png > /tmp/vN.png`) SEBELUM mengubah apa pun, karena
`tools/` biasanya tidak di-commit sehingga tidak ada cara lain memulihkannya.

Dua pasang versi yang isinya berbeda jauh mencetak angka **sama sampai digit terakhir**: v6 (40 cerita) = v9 (kartu
navy) = 97,8389, dan v2 (teks lama) = v11 (teks ditajamkan) = 97,8974. Itu bukan kebetulan: penilai membaca halaman
pada tingkat kelas — jumlah kartu, ada-tidaknya peta/angka/why, keterbacaan kasar — sehingga perubahan di dalam kelas
yang sama tidak menggerakkan angka sama sekali.

Aturan turunan: **kalau satu entri baru mencetak angka yang persis sama dengan entri lama, hentikan iterasi parameter**
— yang berubah ada di dalam kelas yang sama dan tidak akan pernah menembus plafon. Untuk naik kelas, ganti bahasa visual
(struktur blok, hierarki dua tingkat, atau jenis ilustrasi), bukan memperbaiki teks/font/warna yang sudah "benar".
Dan catat: plafon satu susunan terbukti kuat setelah 3+ arah berbeda gagal (v5 98,23 → v6 97,84 / v7 98,01 /
v8 97,60 / v9 97,84 / v10 98,18 / v11 97,90 / v12 96,94) — lapor angka apa adanya, jangan mengulang percobaan
dengan nama baru.

**Keterbacaan mutlak BUKAN pengungkit — halaman paling lega justru mencetak skor terendah.** v12 diuji khusus
untuk hipotesis "terlalu padat di 300 px": 9 kartu 150–160 px, headline 17 px, ringkasan 11,5 px, brief 12,75 px,
30 cerita, gate 41/41 bersih → **96,94 (−1,29 dari v5)**, kemunduran terbesar dari semua percobaan. Membesarkan teks
berarti membuang kartu/cerita dan merusak ritme grid, dan itu lebih mahal daripada tambahan keterbacaan. Aturan:
jangan menukar jumlah kartu/cerita demi ukuran font; kalau teks terasa kecil, potong JUMLAH teksnya.

**Pembesaran huruf hanya boleh TUMBUH KE ATAS, ke ruang vertikal yang sudah kosong.** Kalau ruang kosong ada di
bawah sebuah judul (padding masthead, dek lead), menaikkan ukuran huruf di situ tidak menggeser satu elemen pun —
berbeda dengan semua percobaan "tambah blok" yang selalu memakan tinggi dari bawahnya. Sebaliknya **melebarkan**
teks memaksa re-wrap: baris bertambah, kotak meluber, dan teks terpotong — itu perubahan layout yang menyamar
sebagai perubahan tipe. Uji wajib sebelum kirim: apakah jumlah baris di render 300 px berubah? Kalau ya, batal.
Urutan aman: tanggal (elemen terbesar halaman) → judul lead → baris judul kartu pertama, satu per satu, dan
berhenti sebelum ada elemen lain yang bergerak. Dasar mekanisnya bukan selera: v3 pernah kehilangan 1,85 poin
hanya karena huruf footer DIPERKECIL, jadi ukuran tipe memang dibaca — tetapi memperbesar belum pernah divalidasi
oleh skor, jadi perlakukan sebagai hipotesis (satu entri, satu arah) dan jangan klaim sebagai pengungkit sampai
server mengonfirmasi angkanya.

## Kesalahan mahal (sudah dibayar)

- **DNA format itu per-bounty, bukan universal.** Tata letak yang mencetak tinggi di satu bounty news bisa lebih
  rendah di bounty berikutnya meski strukturnya sama, karena kolam dan lawannya berganti. Tiru juara bounty YANG
  SEDANG digarap, lalu ubah SATU variabel per entri — mengubah peta + angka + ilustrasi sekaligus membuat hasilnya
  tidak bisa dibaca (tidak tahu mana yang menurunkan). Dua entri berturut-turut turun = plafon format sudah dekat;
  berhenti mengiterasi dan kunci `final` pada yang tertinggi.
- Menambah cerita sambil mempertahankan foto besar → kartu menyusut <235 px → skor turun.
- **Breadth BUKAN pengungkit — terbukti dua arah.** Juara menulis "38–40 dated stories", tetapi menaikkan
  cerita 37→40 pada tata letak yang sudah menang (tanpa mengubah grid) mencetak **−0,39 poin**: 3 brief harus
  dipendekkan ke satu baris dan 40 pin berdesakan sampai sisa jarak 9,04 px (ambang 9 px). Mekanismenya: setiap
  record tambahan dimuat dengan memakan pitch/leading, dan halaman yang lebih rapat dinilai lebih rendah walau
  jumlahnya "lebih lengkap". Aturan: setelah versi mencetak skor tertinggi, JANGAN menambah cerita; kalau breadth
  terasa kurang, itu batas format halaman 1024, bukan cacat isi. Laporkan jumlah cerita apa adanya (37 sah).
- Mengganti angka kolom dengan strip horizontal → hanya +0,55 (97,41→97,96), belum cukup.
- Menghapus cerita demi teks besar → −0,89 (v19).
- Menambah detail kecil (angka ke-6, satu foto diganti) tanpa mengubah kelas → skor identik (v24 = v23).
- **Plafon susunan dikenali dari angka, bukan perasaan.** Tiga arah berbeda turun berturut-turut = susunan itu optimum
  lokal; lihat §"Skor IDENTIK dari versi berbeda" untuk aturan berhentinya, dan `references/skor-per-versi.md` untuk
tabel lengkap semua percobaan.
- **Persetujuan vision BUKAN persetujuan juri.** Versi yang vision sebut "lebih baik" (hierarki jelas, ada tempat
  mata berhenti) bisa turun skor: v2 news-28 mencetak 97,90, lalu v4 hanya menambah satu baris ringkasan 22 px dan
  melebarkan peta — dibayar dari masthead −22 px dan lead −22 px → 97,34 (−0,56). Mekanismenya: yang dinilai adalah
  keterbacaan kartu; setiap blok baru yang mengambil tinggi dari kartu/lead membayar lebih mahal daripada yang ia
  berikan. Aturan: setelah satu versi mencetak skor tinggi, iterasi berikutnya mengubah SATU hal dan hal itu tidak
  boleh memotong tinggi kartu, lead, atau briefs — kalau ide baru butuh ruang, ambil dari JUMLAH brief, bukan dari kartu.
- Memaksa 13 kartu tanpa membuang foto → aritmetika grid menang: 3 baris × 250 px tidak muat di sisa 510 px,
  jadi sebagian kartu dipendekkan dan skor turun (v25 = 97,47). Kalau grid tidak muat, **buang foto atau
  briefs**, jangan memotong tinggi kartu.
- **Plat ilustrasi 3D mewah MENURUNKAN skor halaman berita.** Terukur berturut-turut: kartu datar tiga hero
  97,47 → plat 2.5D 93,91 → plat 3D tiga muka + material kaca/logam 93,22. Juri halaman berita menilai
  keterbacaan; gradasi, specular, dan bayangan menambah derau pada teks 9–13 px sehingga blok terlihat sibuk,
  bukan mahal. Simpan 3D untuk game, poster, atau satu hero — jangan untuk grid 13 kartu.
- **Baca skor server SEBELUM iterasi berikutnya** (`GET /api/submissions/<id>` → `scores[].performance.judge.win_rate_micro`).
  Tanpa itu, iterasi berjalan menjauh dari bentuk yang menang: delapan entri berturut-turut dibuat setelah bentuk
  terbaik dan semuanya lebih rendah. Satu iterasi = satu parameter, dan parameter dipilih dari angka skor,
  bukan dari selera atau dari artefak juara yang paletnya beda generasi.
- **Kuota news-image punya plafon TOTAL (sering 20), bukan hanya 10/hari.** Setelah habis, submit dibalas
  `the competition's total of N entries is reached` dan tidak bisa ditambah. Karena itu: audit skor SEMUA entri
  lebih dulu, lalu kunci `final <slug> <submission_id>` pada yang tertinggi — `final` menggantikan entri terakhir,
  terbuka sampai deadline, dan **tidak memakai kuota**. Jangan pernah menganggap entri terbaru = terbaik:
  kasus nyata, entri yang dikira juara (97,47) ternyata kalah dari entri empat versi sebelumnya (97,60).
  Mekanika lengkap: skill `earn-makefun`, bagian d2c "Kuota total & `final`".
- **Kuota harian yang reset-nya jatuh PERSIS di deadline = jatah hari terakhir hangus, bukan bisa dipakai.**
  Bila bounty tutup 00:00Z, submit ke-11 dibalas `today's cap of 10 entries is spent, and the next UTC day starts
  <deadline>, at or after the entries close <deadline>` — pintu dan reset berimpit, jadi tidak ada entri lagi yang bisa
  masuk. Kejadian nyata: entri terakhir (kombinasi juara lengkap, gate 43/43 bersih) selesai dirender tetapi tidak
  pernah ternilai.
  Aturan: cek `makefun status --competition <slug>` (baris `left today`) SEBELUM membangun versi berikutnya; sisakan
  minimal satu jatah untuk versi yang paling diyakini; bila sisa 0 atau reset == deadline, berhenti membangun dan
  kunci `final` pada skor tertinggi.
- **Renderer menulis ke `out/entry.png`; akar repo tidak ikut berubah.** Setelah `python3 tools/render29.py`, sha
  `entry.png` di akar bisa tetap sama persis dan membuat patch tampak "tidak berpengaruh" — padahal hasilnya ada di
  `out/`. Selalu bandingkan **sha berkas yang akan dikirim**, bukan yang paling mudah terlihat:
  `sha256sum entry.png out/entry.png`, lalu ukur `out/entry.png` dengan `ukur.py`. Baru setelah itu salin ke akar repo
  dan commit. Tanpa langkah ini kau bisa membuang satu jam mengubah kode yang sebenarnya sudah bekerja, atau
  sebaliknya mengirim gambar lama sambil mengira sudah dirender ulang.

## Jebakan kanvas (WAJIB dibaca sebelum meniru juara)

Artefak juara bisa 1280×1280, **tetapi RULES bounty news-image menulis "at most 1024 by 1024 pixels"**
(`RULES.txt` baris 6, kit news-image-2026*). Berkas 1280 dicap tidak sah walau komposisinya bagus.
Selalu: baca baris batas di RULES, rancang grid di 1024, dan ukur hasil akhirnya dengan PIL sebelum submit.

## Detail references
- `references/palet-ukur-artefak-bounty-yang-sedang-digara.md` — Palet: UKUR artefak bounty yang SEDANG digarap — arahnya bolak-balik
- `references/repaint-massa-gelap-diukur-per-pita-dan-ritm.md` — Repaint: massa gelap diukur PER PITA, dan ritme kartu adalah invarian
- `references/peta-pin-bernomor-saja-untuk-entri-yang-dini.md` — Peta: pin bernomor SAJA untuk entri yang dinilai juri (bendera = rugi)
- `references/putaran-vision-atas-halaman-yang-sudah-diren.md` — Putaran vision atas halaman yang SUDAH dirender (wajib sebelum kirim)
- `references/anggaran-luas-halaman-hitung-sebelum-menjanj.md` — Anggaran luas halaman: hitung SEBELUM menjanjikan ukuran kartu
- `references/tambahan-juara-20-nov-87-23-di-kolam-21-489-.md` — Tambahan: juara 20 Nov (87,23% di kolam 21.489) — pola `superskie` yang menang BERULANG
- `references/checklist-sebelum-kirim.md` — Checklist sebelum kirim
- `references/tambahan-dari-juara-19-november-86-45-di-kol.md` — Tambahan dari juara 19 November (86,45% di kolam 18.491) — dibedah 2026-11-27
- `references/struktur-juara-27-nov-bingkai-tebal-atas-baw.md` — Struktur juara 27 Nov (bingkai tebal atas-bawah) — struktur tetap, palet bervariasi

## Indeks berkas pendukung

- `references/juara-27nov-struktur.md` — Juara news-27 (gambar operator, 27 Nov 2026) — struktur yang menang

## POLA JUARA 2 BULAN (terukur 2026-12-06)

Sumber: 36 artefak rank 1-2 dari 18 bounty news-image (`GET /api/competitions/<slug>/results` →
`/api/submissions/<id>/artifact.webp`), kontrol pembanding 8 artefak peringkat 20-60, bedah vision 3
karya juara. Data: `/root/makefun/riset-juara-2bln/data/{bedah-ukur.jsonl,bedah-bawah.json,bedah-vision.json}`.

| metrik (median) | juara n=36 | peringkat 20-60 n=8 | arti |
|---|---|---|---|
| kanvas | **1024×1024 (36/36)** | 1024×1024 | gate |
| warna unik | **105.952** | 64.064 | juara jauh lebih kaya |
| palet ≥24px | **3.336** | 2.440 | +37% |
| top10 area % | **29,0** | 41,2 | juara TIDAK didominasi blok besar |
| kepadatan tepi % | **40,7** | 38,3 | lebih padat teks/garis |
| terang % | 68,7 | 73,2 | latar terang, bukan putih kosong |
| saturasi | 0,80 | 0,81 | warna tegas |
| bytes | 226.248 | — | jauh di bawah cap 1 MiB |

Struktur yang TERLIHAT pada 3 juara yang saya bedah (n=3, indikasi bukan gerbang):
`news-image-20261206` rank 1 `01a24910-2ede-772c-b202-930c99e2fd92` — 12 kartu + 18 brief +
6 angka besar + peta 12 pin + ticker 5 headline + timeline 6 entri + kotak WHY IT MATTERS + footer
DATE CHECK; `news-image-20261117` rank 1 `01a1f0ee-95ab-709b-b145-65becec462c0` — 16 kartu +
26 brief + 4 featured + peta 16 pin + timeline; `u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1`
rank 1 `01a24bb1-6134-7199-a987-714c94feefc1` — broadsheet 9 kartu, TANPA peta, menang lewat hierarki
serif + satu angka merah raksasa (189).

**Aturan baru yang dipakai sebagai gerbang:** palet ≥24px ≥2.400 · top10 ≤35% · tepi ≥38% ·
kanvas tepat 1024×1024 · semua angka di atas diukur dengan `bedah_ukur.ukur()` (PIL), bukan perasaan.
Kalau sebuah perubahan menurunkan salah satu metrik ini, perubahan itu harus dibayar dengan bukti
skor, bukan dikirim karena "terlihat lebih rapi".
