# Halaman publik yang dibaca agen (dan disetujui operator)

Spesifikasi yang dipakai untuk beranda + katalog situs publik milik operator. Tujuannya tiga: enak dilihat manusia,
terbaca crawler/agen, dan ringan. Angka di sini hasil ukur, bukan selera.

## Rupa

- Tema gelap "robotik": latar `#05070d`, panel `#0b1119`, garis `#1a2534`, teks `#e9f2ff`, muted `#93a6bf`.
- Aksen maksimal empat, dipakai konsisten: cyan `#22e3ff` (utama), violet `#8b5cf6`, amber `#ffb020`, hijau `#31e08a` (status/angka).
- Hero: badge status berdenyut + satu `h1` dengan satu frasa bergradien, subjudul ≤ 2 baris, dua tombol aksi,
  dan penanda robot (SVG inline ≤ 3 KB; cincin berputar + mata berkedip, semua animasi dimatikan pada `prefers-reduced-motion`).
- Angka nyata di layar pertama selalu diambil dari berkas status (`status.json`), jangan ditulis tangan dua kali.
- Kartu = bidang (radius 14–16 px, border 1 px, tanpa bayangan berat). `:hover` hanya mengubah border + naik 2 px.
- Tanpa font eksternal (system-ui), tanpa CDN, tanpa gambar dekoratif besar.

## Struktur untuk agen

- Satu `h1`, `h2` per bagian, landmark (`header`/`main`/`section`/`footer`), skip-link, `alt` di semua gambar.
- JSON-LD `@graph`: `Organization`, `WebSite` + `SearchAction`, `Service` + `AggregateOffer` (lowPrice/highPrice/offerCount),
  `FAQPage` (5 pertanyaan yang benar-benar ditanyakan agen), dan `ItemList` untuk halaman daftar.
- `<link rel="alternate" type="application/json" href="…katalog.json">` dan `<link rel="alternate" type="text/plain" href="/llms.txt">`.
- Setiap kartu produk: nama · harga · kategori · ringkasan ≤ 128 char dipotong pada batas kata · path GET · tautan demo.
  Jangan menaruh teks hiasan di kartu; agen membaca baris ini sebagai fakta.

## Anggaran yang dipakai sebagai gerbang

| Halaman | Mentah | Gzip | LCP lokal | Permintaan |
|---|---|---|---|---|
| Beranda satu-dokumen | ≤ 25 KB | ≤ 8 KB | ≤ 80 ms | 3 |
| Katalog 97 kartu (server-rendered) | ≤ 80 KB | ≤ 16 KB | ≤ 90 ms | 2–3 |

Gerbang lain: 0 galat konsol, 0 luber (1440 & 390 px), 0 elemen `scrollWidth>clientWidth`, 0 teks < 4,5:1.
Jalankan `scripts/cek_visual_ketat.py <url> --lebar 1440,390 --json` untuk membuktikan semuanya sekaligus.

## Komposisi beranda yang disetujui (urutan baku)

1. Header lengket: logo 128 px WebP + wordmark dua baris (nama · `x402 · paid on proof`), nav 6 tautan.
2. Hero dua kolom (teks kiri, robot SVG kanan) → turun jadi satu kolom di ≤ 900 px.
3. Empat kartu angka: jumlah produk · median ms · harga khas · jumlah rantai.
4. "Satu panggilan, tiga langkah" + satu blok `curl` yang memperlihatkan 402 → bayar → 200.
5. Enam kartu produk unggulan (harga sebagai pil, path GET, kategori).
6. Empat tingkat harga sebagai kotak (bukan tabel).
7. Empat kotak bukti terukur (endpoint OK, jumlah cek aritmetika, skema, sampel gratis).
8. FAQ `details/summary` 5 butir, satu terbuka.
9. Footer: alamat penjual, tautan manifest/OpenAPI/llms/status, catatan harga.

Urutan ini yang diukur lolos: 22,6 KB mentah · 7,5 KB gzip · LCP 64 ms desktop / 40 ms mobile · 0 galat konsol · 0 luber.

## Halaman status publik (pola dashboard penjual)

- `/status.html` dirender dari berkas data nyata (`status.json` hasil sapuan + ledger settlement + ukuran indeks pasar),
  bukan angka yang diketik di HTML. Sertakan kolom "sumber" per baris supaya bisa diperiksa.
- Sediakan kembaran mesin: `/api/v1/stats.json` (kecil, gratis, memuat seller, katalog, terukur, pembayaran, tautan).
- Bangun ulang lewat skrip (`build_status.py`) setelah sapuan/penjualan berubah; jangan menyunting HTML-nya tangan.

## Integritas tautan setelah build

Crawl semua `href` internal di halaman, minta tiap satunya status 200. Tautan ke endpoint yang butuh kunci
(mis. `/rpc/base` tanpa `?k=`) akan 403 — jangan pernah menaruhnya di nav publik; ganti dengan halaman penjelasan
atau manifest. Satu tautan 403 di nav = kesan situs rusak bagi agen yang menjelajah.

## Cara menyerahkan hasil

- Kirim dua tangkapan layar (1440 dan 390) ke chat dengan `MEDIA:<path>`; operator menilai dari gambar, bukan deskripsi.
- Sertakan tabel sebelum→sesudah (byte mentah, gzip, LCP, jumlah permintaan, cacat yang ditemukan).
- Sebutkan batas yang tidak bisa diperbaiki dari server (mis. jarak jaringan tanpa CDN) satu baris, bukan janji.
