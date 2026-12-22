# Anggaran tangkapan layar — angka terukur

Cap platform: **262.144 B (256 KiB) per berkas**, 3–4 berkas, yang pertama
menurut nama = sampul. Semua angka di bawah diukur di VPS ini pada satu frame
nyata dari entri GELANGGANG (kanvas 1280×720).

## 1. Sumber 24-bit

Satu tangkapan 1280×720 dari Chrome headless: **492.074 B = 480,5 KB** — 1,88×
di atas cap. Jadi PNG 24-bit **selalu** melewati cap untuk game penuh layar;
konversi bukan pilihan, itu keharusan.

## 2. Tabel konversi (frame yang sama)

| Format | Byte | KB | PSNR | Lolos cap |
|---|---|---|---|---|
| PNG 24-bit | 492.074 | 480,5 | ∞ (acuan) | tidak |
| JPEG q95 | 161.744 | 158,0 | 35,31 | ya |
| JPEG q92 | 126.090 | 123,1 | 34,48 | ya |
| JPEG q90 | 116.633 | 113,9 | 33,96 | ya |
| **JPEG q88** | 106.819 | 104,3 | 33,44 | ya |
| JPEG q85 | 95.862 | 93,6 | 32,79 | ya |
| PNG indeks 256 | 160.174 | 156,4 | 32,70 | ya |
| **PNG indeks 192** | 145.200 | 141,8 | 32,52 | ya |
| PNG indeks 128 | 126.436 | 123,5 | 30,71 | ya |
| PNG indeks 96 | 113.511 | 110,9 | 30,30 | ya |
| PNG indeks 64 | 97.719 | 95,4 | 28,48 | ya |

Kesimpulan untuk scene bergradasi (game kita bergaya lukis): **JPEG q88 menang**
— 104 KB pada PSNR 33,4, sedangkan PNG terindeks 192 butuh 142 KB untuk PSNR 32,5.
Untuk scene ini, PNG terindeks dipakai hanya bila tidak boleh ada artefak blok.

## 3. Kapan PNG justru jauh lebih baik

Diuji dengan pixel art sintetis (palet 16 warna, 64×56 lalu diperbesar ×20
dengan nearest):

| Format | Byte | PSNR |
|---|---|---|
| PNG 24-bit | 17.087 | ∞ |
| PNG indeks 16 | **6.545** | ∞ (lossless) |
| PNG indeks 64 | 6.545 | ∞ |
| JPEG q90 | 198.367 | 25,34 |
| JPEG q95 | 245.816 | 25,78 |

JPEG di sini **30× lebih besar dan merusak** warna tepi. Aturan: gambar datar
(palet terbatas, tepi tajam) → PNG terindeks; gambar bergradasi → JPEG q88.

## 4. Ambang mutu

- PSNR ≥ 33 dB: perbedaan tidak terlihat pada tangkapan layar game.
- PSNR 30–33 dB: aman untuk latar, berisiko pada teks HUD kecil.
- PSNR < 30 dB: warna bergeser terlihat; naikkan palet/kualitas **atau**
  perbaiki komposisi (latar terlalu berisik).
- Jangan menaikkan kualitas hanya untuk PSNR: byte yang tersisa lebih berguna
  untuk satu tangkapan tambahan (juri menghargai keadaan akhir).

## 5. Urutan & isi tangkapan

| # | Isi | Kenapa |
|---|---|---|
| 1 (sampul) | permainan sedang berjalan + HUD | juri melihat ini pertama kali |
| 2 | momen aksi (tabrakan/tembakan/skor naik) | membuktikan mekanik |
| 3 | keadaan akhir dengan baris hasil | membuktikan ada akhir |
| 4 (opsional) | layar judul atau variasi level | membuktikan kedalaman |

## 6. Perintah

```bash
S=~/.hermes/skills/creative/online-game-build/scripts
python3 $S/game_smoke.py dist --frames 4 --outdir shots --ketat
ls -l shots/ | awk '{print $5, $9}'
```

`game_smoke.py` mengonversi otomatis hanya bila 24-bit melewati cap, dan mencetak
`dari_kb → ke_kb` + PSNR supaya trade-off-nya tercatat, bukan disembunyikan.
