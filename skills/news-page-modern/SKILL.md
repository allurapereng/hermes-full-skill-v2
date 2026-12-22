---
name: news-page-modern
description: "Use when building a modern news front page from wire data."
version: 1.2.0
author: Hermes Agent (for operator)
license: MIT
category: creative
tags:
  - news
  - layout
  - visual-hierarchy
  - chrome-headless
  - 1024
triggers:
  - "halaman berita dari data wire"
  - "bounty news-image"
  - "render halaman berita 1024x1024"
  - "layout berita modern"
dependencies:
  - python3
  - google-chrome
  - pillow
metadata:
  hermes:
    tags:
      - news
      - layout
      - visual-hierarchy
      - chrome-headless
      - 1024
    related_skills:
      - makefun-site-dna
      - news-image-dna
      - makefun-no-regression
---

# Halaman Berita Modern (resep yang disetujui operator, 30 Nov 2026)

Dipakai saat harus mengubah kumpulan berita (wire/edisi harian) menjadi SATU gambar halaman
news 1024x1024 yang terasa modern — bukan koran. Versi ini disetujui operator setelah 9 iterasi.

## When to use

- bounty `news-image-*` di make.fun, atau halaman berita/edisi harian apa pun
- setiap kali punya data cerita: headline, ringkasan, region, bidang, status, jam, outlet, tempat, lat/lon
- setiap kali output harus satu gambar (1024x1024, <= 1 MiB) yang terbaca di 300 px

- Bukan untuk: desain ulang UI aplikasi atau dashboard (pakai skill frontend/design); ini khusus satu halaman berita 1024x1024 dari data wire.

## Urutan kerja

1. **Kumpulkan data cerita** ke satu modul python (contoh nyata: `repo-n29e/tools/data_e.py`
   dengan `CERITA`, `ANGKA`, `DATECHECK`, `TIMELINE`). Tiap cerita butuh: n, kind ('lead'/'card'/'brief'),
   region, field, status, head, sum, src, time, place, lat, lon.
2. **Bangun HTML/CSS** (bukan PIL) lalu render dengan Chrome headless:
   `/opt/google/chrome/chrome --headless --disable-gpu --no-sandbox --hide-scrollbars
    --window-size=1024,1024 --virtual-time-budget=6000 --screenshot=out.png file://page.html`
3. **Ukur** hasilnya: `PIL.getcolors()` (warna unik, palet >=24 px, top-10 %) + cek tidak ada luber.
4. Ulangi hanya bila ada cacat terukur.

## Prinsip dari sumber

- **Hierarki cetak = CVI (Center of Visual Impact).** Poynter: pembaca harus punya satu titik masuk
  yang menarik pandangan lebih dulu; mata lalu bergerak menurut ukuran, posisi, dan kontras. Tata
  letak di bawah (pita angka + dua hero + grid) adalah penerapan CVI: angka memimpin, hero kedua.
- **Front page adalah latihan menyusun, bukan mendekorasi.** NYT: hierarchy, article type, graphic
  impact, visual balance; sketsa dulu sebelum detail. Karena itu urutan kerja selalu data → sketsa
  struktur → render → ukur.
- **Dua detik, satu pekerjaan.** Kartu berita di feed harus menghentikan jempol dulu (satu wajah,
  satu gambar, atau satu baris); kanvas vertikal 4:5 (1080×1350, versi besar 1920×2400). Untuk
  keluaran 1024×1024, prinsipnya tetap: satu fokus, sisanya jenjang pendukung.
- **Beberapa hierarki bertumpuk.** Homepage berita punya hierarki atas-lipatan, tengah, dan bawah;
  jangan memaksa semua cerita sederajat. Grid 9 kartu + briefs memberi tiga tingkat kedalaman.

## Tata letak final (yang disetujui)

```
header kecil (kicker + tanggal besar + jumlah cerita)
PITA 6 ANGKA BESAR  -> tiap angka: border atas warna region, angka 19 px, label 7 px
BARIS ATAS          -> kiri: 2 HERO berdampingan (ikon 96 px, headline 14,5 px)
                       kanan: PETA dunia 296 px lebar, tinggi mengisi kolom (flex:1)
GRID 9 KARTU        -> 3x3, nomor 3..11, ikon 82 px, border atas warna region
BRIEFS 33           -> 3 kolom, tiap baris: ikon 14 px + bendera 11 px + tempat tebal + judul + outlet
footer              -> "every story dated · every outlet named · scenes drawn"
```

Kunci yang membuatnya dinilai bagus:

- **angka memimpin** (pita 6 angka di atas), bukan judul
- **dua hero**, bukan sembilan kartu seragam
- **peta di pojok kanan atas** dengan pin bernomor 1..N yang cocok dengan nomor kartu
- **ikon unik per kartu** (set `_USED`: ikon yang sudah dipakai tidak boleh muncul lagi)
- **satu ikon per kartu — jangan ikon ganda.** Menambah ikon mini di sudut kartu ditolak operator
  ("jangan ada ikon ganda"); keragaman datang dari memilih ikon BERBEDA antar kartu, bukan menumpuk
  dua ikon dalam satu kartu.
- **semua briefs berilustrasi** (ikon 14 px) + bendera — tidak ada baris kosong
- **warna region sebagai sistem**: border atas, chip, pin, bendera, dan warna angka
- tanpa latar krem, tanpa serif klasik, tanpa garis tipis gaya cetak

## Cara melapor & iterasi dengan operator

- Kirim **PNG-nya ke chat** (`MEDIA:/path.png`), bukan deskripsi. Operator menilai dari gambar;
  laporan naratif tanpa gambar dianggap belum jadi.
- Sertakan **angka** di setiap kiriman: bytes, dimensi, jumlah cerita, jumlah kartu, jumlah pin,
  jumlah warna unik. Tanpa angka, klaim "lebih bagus" tidak dipercaya.
- **Satu perubahan terukur per iterasi**, dan sebut apa yang berubah dari versi sebelumnya.
- Kalau arah belum jelas, buat **beberapa varian dalam satu putaran** (mis. D1 vs D2) dan biarkan
  operator memilih nomor — jangan berdebat dengan satu usulan.
- Jangan pernah menyebut skor juri atau "dijamin menang"; yang boleh disebut hanya metrik yang kau ukur
  sendiri (bytes, warna, pin) dan fakta bahwa operator menyetujui rupanya.
- Kalau satu patch gagal (skrip error), **perbaiki lalu render ulang sebelum melapor** — jangan
  mengirim gambar dari versi lama sambil menyebutnya versi baru.

## Aset yang harus ada

| Aset | Lokasi | Catatan |
|---|---|---|
| 36 ikon warna | `/root/makefun/iko/*.svg` | OpenMoji (CC BY-SA), di-inline ke HTML |
| peta daratan | `/root/makefun/peta/land.geojson` | Natural Earth 110m, proyeksi equirectangular |
| generator contoh | `/root/makefun/gen_news_E.py` | menghasilkan `news-K.png` (versi disetujui) |
| data contoh | `/root/makefun/repo-n29e/tools/data_e.py` | 46 cerita 29 Nov 2026 |

Ambil ikon baru: `curl -sSL -o iko/<HEX>.svg https://cdn.jsdelivr.net/gh/hfg-gmuend/openmoji@latest/color/svg/<HEX>.svg`

Pemetaan lengkap **bidang → kode ikon**, alokator ikon unik, dan resep peta dunia (GeoJSON + proyeksi
+ pin bernomor): `references/ikon-dan-peta.md`. Baca itu sebelum menulis generator dari nol — mengulang
pemetaan dari ingatan menghasilkan ikon yang tidak cocok topik.

## Jebakan (gejala -> obat)

- **Gambar tidak muncul** di Chrome headless -> `file://` kadang diblokir; inline SVG (baca file, tempel)
  atau ubah ke data URI base64.
- **Semua kartu ikonnya sama** -> pilih per kartu dengan set unik, bukan per bidang saja.
- **Ruang kanan longgar di bawah peta** -> peta `height` dinaikkan + `svg{flex:1}` dalam kolom flex. JANGAN mengisi
  kelonggaran itu dengan panel tambahan (daftar region, date check, catatan) — operator menolak kolom peta yang
  ditambahi blok dan meminta petanya saja yang dibesarkan.
- **Baris briefs kosong tanpa gambar** -> tiap `<li>` disisipi ikon 14 px; jangan hanya bendera.
- **Markup dipotong dengan `s.find`** -> mudah menyisakan `</div>` dan memicu IndentationError;
  setelah patch, selalu jalankan skrip sekali dan periksa baris terakhir.
- **Pin peta 0** -> lat/lon sering string/None; konversi `float()` dengan try/except, lewati bila gagal.
- **Font emoji tidak dirender** -> jangan pakai emoji; pakai SVG inline (terbukti).

## Perintah verifikasi

```bash
python3 /root/makefun/gen_news_E.py            # render + cetak jumlah pin & bytes
python3 -c "from PIL import Image;im=Image.open('/root/makefun/news-K.png');print(im.size,len(im.getcolors(4000000)))"
ls -l /root/makefun/news-K.png                 # harus <= 1 MiB untuk bounty
```

## Batas jujur

- Ikon = ikon topik berwarna, bukan adegan per cerita (juara menggambar adegan: tanker, parlemen, peta).
- Bendera yang dipakai adalah motif REGION, bukan bendera negara, kecuali data punya kode negara.
- Skor juri tidak dijamin: halaman ini disetujui secara visual oleh operator, belum tentu menembus 98 %.

## Detail references
- `references/angka-dan-riwayat.md` — angka dan riwayat halaman berita

## Sumber

- `https://www.poynter.org/reporting-editing/2015/the-washington-posts-new-website-print-inspired-hierarchy/` — CVI: satu titik masuk visual; ukuran/posisi/urutan membentuk hierarki (dibuka 2026-12-21).
- `https://nytimes.com/times-insider/2014/07/15/building-the-front-page` — front page = hierarchy, article type, graphic impact, visual balance; sketsa lebih dulu (dibuka 2026-12-21).
- `https://nadvi.me/journal/news-card-design-two-seconds` — kartu 4:5 (1080×1350 / 1920×2400), satu fokus untuk menghentikan jempol dalam dua detik (dibuka 2026-12-21).
- `https://prateeksha.com/blog/news-website-design` — homepage berita = beberapa hierarki bertumpuk; tiga detik untuk membuktikan relevansi (dibuka 2026-12-21).

## Verifikasi

- Jalankan `python3 /root/makefun/gen_news_E.py`; cetak ukuran gambar, jumlah warna unik, jumlah pin, dan bytes — harus <= 1 MiB.
- Ulangi render 2× dan bandingkan hash/angka; hasil harus stabil sebelum dilaporkan.
- Kontrol negatif: satu cerita tanpa lat/lon harus dilewati (pin tidak bertambah) tanpa menghentikan render.
