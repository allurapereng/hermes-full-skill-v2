# Penerapan: frontpage berita harian make.fun (news-image-*)

## Penerapan: frontpage berita harian make.fun (news-image-*)

**Batas keras dibaca dari RULES bounty itu, bukan dari kebiasaan.** Kelas news-image harian: satu gambar,
**≤1 MiB**, **≤1024×1024**, PNG/JPEG, dinilai pada **~300 px** (bukan ukuran penuh). Generator 1600×2200 hanya
sah bila RULES memang memintanya — gambar di atas 1024 px ditolak sebelum dinilai.

Lima kriteria juri (tertulis verbatim di RULES, diputuskan pada **perbedaan pertama**):
1. **satu hari + tanggal** — peristiwa khas hari itu, terbaca di gambar, tanggal tercantum; hari sebelum
   tanggal rujukan panitia kalah otomatis;
2. **seleksi & keluasan** — cerita paling berdampak, lintas region & bidang, bukan satu negara/beat;
3. **terbaca** — pembaca yang melewatkan hari itu bisa menangkap kejadiannya dari gambar + label pendek,
   tanpa yang mustahil/bertentangan/bohong;
4. **jujur** — seperti diberitakan, tanpa hype atau spekulasi yang disajikan sebagai fakta;
5. **craft** — satu komposisi, digambar bersih, terbaca di ~300 px, tanpa smudge/artefak/teks rusak.

Kalimat penutup instruksinya penting: **"Detail for its own sake does not count."** Kepadatan bukan tujuan —
9 cerita paling berdampak mengalahkan 35 cerita acak. (Data lama 35 cerita/9 region adalah pola satu era;
sekarang yang dinilai seleksi, bukan jumlah.)

### Aturan produksi yang terbukti menaikkan skor
- **Headline harus muat UTUH.** Elipsis `…` = informasi hilang, dan itu cacat pertama yang dilihat penilai.
  Tulis ≤50 karakter untuk kartu selebar 1/3 halaman 1024 px, lalu verifikasi
  `" ".join(lines) == headline` per kartu — jangan percaya pembungkusan otomatis.
- **Strip jumlah per region** (`MIDEAST 3 · AMERICAS 2 · EUROPE 2 · AFRICA 1 · GLOBAL 1`) memberi bukti keluasan
  yang bisa dihitung penilai, dengan biaya tinggi hanya ~30 px.
- **Sumber per kartu** (BBC · Guardian · Al Jazeera · NPR) membuat kriteria "jujur" bisa diperiksa, dan footer
  menyebut tanggal yang sama.
- **Jangan andalkan ikon kecil.** Di 300 px ikon jadi bintik dan tidak menambah skor; teks besar dan kontras
  lebih bernilai. Elemen visual yang berbayar adalah yang membawa angka (strip, peta berlabel), bukan hiasan.
- **Verifikasi 300 px, bukan 1024 px:** simpan `img.resize((300, 300), LANCZOS)` lalu tanya vision tiga hal —
  ada elipsis? semua headline terbaca? skor craft 0–10. Iterasi **satu** variabel (panjang headline → ukuran
  font → strip wilayah), jangan tiga sekaligus.

### Penerapan: screenshot dashboard (kelas program/v1)

Rubrik 10 komponen yang sama dipakai untuk dashboard, tapi bobot perbaikannya berbeda:

- **Komponen 8 (gambar/ilustrasi) memang rendah pada tabel data — jangan dikejar dengan hiasan.** Yang berbayar
  adalah elemen visual yang membawa angka (bar proporsional, strip hitungan), bukan ikon dekoratif yang jadi
  bintik pada ukuran tampil.
- **Perbaiki komponen 4–5 (keterbacaan/kontras) lewat token CSS**, bukan dengan menambah elemen: gelapkan
  variabel teks sekunder (`--muted`, `--faint`) — byte-nya netral sehingga anggaran teks sumber tidak bergerak,
  dan tata letak tidak bergeser. Sesudah perubahan token wajib render ulang; screenshot lama menampilkan gaya lama.
- **Tolak sebagian saran rubrik, dengan alasan tertulis.** Saran yang menghapus bukti yang diminta kriteria juri
  (mis. memindahkan rumus nilai ke tooltip) atau yang melewati batas teks sumber memperburuk skor walau menaikkan
  satu komponen. Catat penolakan + alasannya, lalu perbaiki yang muat.
- **Skor diri harus turun ke angka**: 10 komponen, total /50, tiga kelemahan + perbaikan berangka. "Sudah bagus"
  bukan hasil audit.

