# Teks peluncuran token (bio, deskripsi, lore)

Dipakai saat operator minta identitas koin: bio akun X, deskripsi token untuk metadata,
tagline, lore untuk pinned tweet, dan tweet pembuka.

## Paket yang diserahkan sekaligus

| Bagian | Batasan | Catatan |
|---|---|---|
| Nama tampilan + @handle | — | satu baris, huruf besar konsisten |
| Bio X | **≤160 karakter** | sediakan 3 alternatif dengan nuansa berbeda |
| Tagline | 2–4 kata | untuk banner/logo, bukan kalimat panjang |
| Deskripsi token | 60–70 kata | versi panjang untuk metadata; sediakan versi 30 kata |
| Lore / pinned tweet | 4–6 paragraf pendek | menjelaskan "kenapa ada", bukan janji harga |
| 3 tweet peluncuran | ≤280 karakter | satu tesis, satu cara kerja, satu ajakan |
| Arah visual | palet + konsep logo | hindari klise (otak menyala, robot humanoid) |

Hitung panjang bio dan tweet dengan alat (`python3 -c "print(len(s))"`), jangan dikira-kira —
X memotong 160 karakter dan bio yang terpotong merusak kesan pertama.

## Aturan isi

- **Bahasa Inggris untuk teks publik**, Bahasa Indonesia untuk penjelasan ke operator.
- **Jangan menjanjikan produk yang belum ada.** Kalau agent-nya belum dibangun, deskripsi
  menyebut apa yang *dilakukan sistem sekarang* dan roadmap memuat sisanya. Klaim "AI yang
  mengambil keputusan" untuk koin tanpa agent adalah utang yang ditagih pembeli dalam 24 jam.
- **Tanpa angka karangan**: jangan tulis "holder 10.000" atau "audit oleh X" sebelum ada.
- **Nada**: tenang dan spesifik mengalahkan superlatif. "Reads the chain, reasons, acts" lebih
  dipercaya daripada "next 100x gem".
- **Visual**: monogram/visor/geometri gelap lebih terlihat mahal daripada ilustrasi robot 3D
generik; satu aksen warna (cyan/violet) konsisten di logo, banner, dan situs.

## Hubungan dengan panel

Teks ini masuk ke tab **DAYA TARIK** lalu disimpan sebagai **brand kit**, dan skor kesiapan
menilai panjang deskripsi, format handle X, serta keterbacaan logo. Jadi tulis deskripsi
≥60 kata dan pastikan handle berbentuk `@nama` supaya skornya jujur tinggi, bukan tinggi
karena kolomnya diisi asal.
