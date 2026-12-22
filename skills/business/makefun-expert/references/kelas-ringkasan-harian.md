# Kelas ringkasan harian (gambar berita 1 halaman)

Dipakai untuk bounty bertipe "sum up <tanggal> world news in one image": satu gambar 1024×1024 yang dinilai
model penilai make.fun (pasangan game, skor = 0,5 + margin/10).

## 1. Panen

Jendela: **24 jam terakhir** (jangan hanya "hari ini" — saat bounty baru buka beberapa jam, berita hari itu masih
sedikit; jendela bergulir mengisi 30–40 cerita). Dedupe dengan menormalkan judul (huruf kecil, buang non-alfanumerik,
potong 45 karakter).

Feed yang terbukti hidup dari VPS (uji sendiri, buang yang mati):

```
BBC            https://feeds.bbci.co.uk/news/world/rss.xml
Guardian       https://www.theguardian.com/world/rss
Al Jazeera     https://www.aljazeera.com/xml/rss/all.xml
ABC (AU)       https://www.abc.net.au/news/feed/51120/rss.xml
SCMP           https://www.scmp.com/rss/91/feed
Times of India https://timesofindia.indiatimes.com/rssfeeds/296589292.cms
Japan Times    https://www.japantimes.co.jp/feed/
France 24      https://www.france24.com/en/rss
CBC            https://www.cbc.ca/webfeed/rss/rss-world
Sky News       https://feeds.skynews.com/feeds/rss/world.xml
NPR            https://feeds.npr.org/1004/rss.xml
DW             https://rss.dw.com/rdf/rss-en-world
```

Tanggal RSS datang dalam tiga bentuk (`pubDate`, `dc:date`, `published`/`updated`); parse RFC-822 dulu, lalu
ISO dengan regex, dan jangan mencampur offset zona waktu saat membandingkan jendela.

## 2. Seleksi (ini yang paling menentukan skor)

1. **Region** dari kata kunci judul; bila tak ada, jatuh ke region default sumbernya (Times of India → SOUTH ASIA,
   SCMP/Japan Times → EAST ASIA, ABC → OCEANIA, CBC/NPR → AMERICAS).
2. **Skor kepentingan**: kata keras (`war`, `killed`, `missile`, `tariff`, `election`, `tribunal`, `sanction`,
   `nuclear`, `ceasefire`, `flood`, `oil`, `crisis`, `protest`, `resign`, `court`, `refugee`, `quake`) diberi bobot
   4–7; **penalti** untuk berita domestik/ringan (`jury awards`, `court upholds … ranch road`, `divorce`,
   `widow`, `neighbour`, `padel`, `steelers`, `teacher's licence`, `sells for`, `homes now cost`, `book of the year`,
   `ambulance delay`, `greyhound racing`, olahraga/selebriti/properti).
3. **Kuota**: maksimum 6 per region, maksimum 2 per tema (tarif/Trump/Rusia/Yaman/Palestin/Bangladesh/Taiwan) —
   tanpa itu hasilnya enam variasi berita tarif dan kolom region lain kosong.
4. Target: **30–36 cerita, ≥8 region**. Di bawah 18 cerita atau <7 region, lebih baik tidak mengirim.
5. Klasifikasi bidang (Conflict/Politics/Economy/Justice/Climate/Society/Culture/Science) dipakai untuk label kartu;
   jangan biarkan satu bidang >6 kartu kalau ada bahan lain.

## 3. Tata letak yang terukur

- Masthead: `MORNING EDITION` kecil, **hari + tanggal 54–60 px** (elemen terbesar di halaman).
- Baris fakta: `<N> STORIES · <R> REGIONS · <tanggal>` — N dan R dihitung dari data.
- **Hero**: satu cerita terbesar (label region + bidang, headline 30–34 px, sumber).
- Strip region: chip `<REGION> <n>` urut menurun, jumlahnya sama dengan total cerita.
- Grid: sisanya dalam 5 kolom; headline 15–16 px tanpa elipsis (pilih satu ukuran yang memuat SEMUA judul),
  label region 9 px, sumber 9 px, nomor urut.
- Footer: daftar outlet + `1 PAGE · <tanggal>`.
- Palet 3 warna; teks sekunder tetap ≥4,5:1 kontras.

## 4. Audit sebelum kirim

1. Generator mencetak fakta: `cards`, `regions {…}`, ukuran font minimum, jumlah blok yang keluar kotak (`spills`).
   Semua blok wajib "inside their boxes" dan `spills 0`.
2. Jumlah chip region == jumlah cerita; angka di masthead == jumlah kartu + hero.
3. Crop masthead + strip, perbesar 2×, minta model mengutip apa adanya, cocokkan dengan log generator
   (jangan percaya bacaan vision pertama — sering mengarang jumlah/region).
4. `check --kit . --repo <repo> --transcripts <tar>` → 0 fail (kit terbaru, bukan salinan level lama).
5. Kirim dengan `--bundle`, lalu poll status; jangan kirim ulang selama `submitted`/`preparing`/`running`.

## 5. Angka acuan (bounty $100)

| versi | isi | rate |
|---|---|---|
| v1 | 25 cerita · 4 region | 94,13% (7W 4D 1L) |
| v2 | 25 cerita · 9 region · sumber per kartu | 96,80% (10W 2D 0L) |
| top-1 | 36 cerita · 9 region | 99,08% |

Pelajaran: sebaran region menaikkan rate paling murah (tanpa menambah cerita); kepadatan cerita adalah lever
berikutnya untuk mengejar pemenang.
