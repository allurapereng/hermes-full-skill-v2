# Kenapa karya ≥98 % terlihat kaya warna — angka dan tekniknya

Sumber: panen 10 submission skor tertinggi `news-image-20261129` (artefak dev, 1024×1024),
diukur dengan `PIL.getcolors()` + satu bedah vision pada peringkat 1.
Berkas: `/root/makefun/panen-98/` (`metrik.json` + 10 webp). Alat panen: `/root/makefun/panen98.py`.

## Angka

| # | skor | warna unik | palet nyata (≥24 px) | 10 warna teratas |
|---|---|---|---|---|
| 1 | 98,8207 | 72.745 | 4.222 | 29,6 % |
| 2 | 98,7786 | 76.813 | 3.736 | 33,6 % |
| 3 | 98,6931 | 77.350 | 4.180 | 28,5 % |
| 4 | 98,6893 | 106.681 | 3.312 | 22,6 % |
| 6 | 98,6648 | 72.972 | 3.907 | 29,6 % |
| 8 | 98,6395 | 90.275 | 4.025 | 28,8 % |
| 9 | 98,6377 | 106.533 | 3.169 | 27,5 % |
| 10 | 98,5975 | 55.507 | 3.738 | 25,3 % |
| **kita (edisi-46)** | 97,35–98,17 | **30.439** | **2.685** | **51 %** |

Dua defisit terukur, bukan selera:

1. **Kekayaan warna 2–3,5× kurang.** 55.000–107.000 vs 30.439.
2. **Halaman kita didominasi sedikit warna.** 10 warna teratas menutupi **51 %** area; juara hanya **22–34 %**.
   Artinya bidang besar kita (kertas krem) rata dan kosong, sedangkan bidang besar mereka bertekstur.

## Teknik yang membuat mereka kaya (hasil bedah peringkat 1)

- **Latar ber-grid halus** (garis/titik ~10 px, abu sangat muda) di seluruh kertas. Ini yang menurunkan
  top-10 % dan menaikkan warna unik tanpa mengganggu teks. Satu lapisan, efek besar.
- **Ilustrasi flat 3–5 warna per kartu**, tanpa outline tebal; bentuk ditentukan batas warna.
  Gradien hanya di latar lead dan kotak angka (vertikal halus).
- **Header bar warna per region selebar kartu** (bukan tag teks kecil).
- **Badge nomor** (angka putih di lingkaran gelap) di kartu-kartu utama.
- **Bayangan halus** di bawah kartu (`0 2px 4px rgba(0,0,0,.1)`) supaya terangkat dari grid.

## Cara mengukur sendiri

```python
from PIL import Image
im = Image.open(path).convert('RGB')
c = im.getcolors(maxcolors=3000000) or []
c.sort(reverse=True)
area = im.size[0]*im.size[1]
print('warna unik', len(c),
      '| palet nyata', len([x for x in c if x[0] >= 24]),
      '| top10', round(sum(x[0] for x in c[:10])/area*100, 1), '%')
```

Target realistis untuk edisi berikutnya: warna unik ≥ 55.000, palet nyata ≥ 3.500, top-10 ≤ 35 %.
Kalau salah satu masih di bawah, jangan klaim "lebih berwarna" — v7 sendiri punya 34.350 warna.

## Alat memproduksi rupa (terverifikasi jalan di VPS ini)

Menggambar lewat PIL menghasilkan bentuk "kuno"; tiga jalur yang lebih cepat dan modern:

1. **HTML/CSS → Chrome headless screenshot.** Paling cepat untuk tata letak modern (kartu radius,
   header bar, grid, tipografi sans). `chrome --headless --disable-gpu --no-sandbox --hide-scrollbars
   --window-size=1024,1024 --screenshot=out.png file:///page.html`. Ukuran kanvas ikut `--window-size`,
   jadi tulis `body{width:1024px;height:1024px}` supaya tidak ada scaling.
2. **three.js (3D nyata) → Chrome headless.** Untuk ilustrasi volumetrik: `MeshPhysicalMaterial`
   (roughness .22, metalness .35, clearcoat .9) + 3 lampu (key bershadow PCFSoft map 2048², ambient,
   rim berwarna) + plane lantai putih yang menerima bayangan. Jalan tanpa GPU dengan flag
   `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --virtual-time-budget=8000`.
   Pakai three **0.150.1**: build 0.160+ hanya berisi stub peringatan, bukan kode renderer.
   Kamera orthografis −7.6..7.6 menjaga objek 4×3 tidak terpotong tepi.
3. **Generator parametrik PIL** untuk pustaka bentuk massal (contoh: 12 keluarga × 8 varian × 5 palet =
   480 panel, 2,3 MB, gratis). Cocok untuk pustaka ikon, bukan untuk ilustrasi yang harus terlihat tangan.

Catatan metrik: **desain flat yang bersih punya top-10 ≈ 98 %** (hanya beberapa warna solid). Jadi
pita 22–34 % hanya berlaku untuk gaya "rich" (tekstur/ilustrasi bertingkat). Jangan menolak desain flat
hanya karena metrik warnanya rendah — pilih metrik sesuai gaya yang sedang dikejar.

Kalau operator menolak dengan kata "kuno": jangan tambah tekstur di atas halaman lama. Ganti bahasa rupa
(latar bersih vs kertas krem, sans-serif rapat vs serif klasik, kartu sebagai bidang vs garis koran),
buat 2–3 arah sekaligus, kirim semuanya, biarkan dia memilih nomor.

## Yang ditolak (jangan dipakai sebagai ilmu)

- "Saturasi perseptual naik X %" — yang diukur hanya jumlah RGB berbeda, bukan persepsi.
- "RGB eksak" untuk bidang rata: halaman digambar 2× lalu di-resample, jadi bidang bisa meleset 0–2 satuan.
- "Lantai 28.000 warna" sebagai aturan panitia — itu kunci regresi buatan sendiri.
