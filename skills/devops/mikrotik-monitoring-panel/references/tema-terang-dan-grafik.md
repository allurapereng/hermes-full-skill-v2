# Tema terang, status hidup/mati, grafik sumbu ganda

## Aturan operator (mengalahkan selera desain)

- Panel pakai **tema terang/putih** (`#f5f7fb` latar, kartu putih, border tipis, bayangan halus, aksen biru/ungu).
  Operator pernah menegur "tampilan tetap kamu pakai putih" sesudah panel dibuat gelap.
- **Teks status hidup = HIJAU tua `#14532d`**, **mati = MERAH tua `#7f1d1d`**. Pil `✓ ONLINE` / `✕ OFFLINE`
  atau `AKTIF` / `MATI` dengan latar mint (`#f0fdf4`) vs merah-muda (`#fff5f2`) + border solid.
  Baris daftar: hidup → nama hijau, border kiri hijau; mati → nama merah, latar merah muda.
- Kontras untuk teks 10–11 px wajib ≥4,5:1: jangan pakai `#22c55e` di atas `#f0fdf4`. Tambahkan `✓`/`✕`
  di pil supaya status tidak bergantung warna saja (buta warna).

## Kelas yang benar-benar di-set JavaScript (bukan yang ditulis di CSS)

| Bagian | Kelas nyata di JS | Kesalahan umum |
|---|---|---|
| status header | `status ok` / `status off` | CSS menata `.status.on` → selalu merah |
| modal setelan | `tirai buka` | CSS menata `.tirai.tampil` → modal tak terbuka |
| tombol refresh | `rfr jalan` | CSS menata `.rfr.on` |
| pil baris PPPoE | `pil on` / `pil off` / `pil non` | tidak ditata → pil tak berwarna |
| label durasi baris | `dhidup` (hijau) / `dmati` (merah) | ditata abu tanpa warna |

Selalu `grep -n 'className\|classList'` di file HTML sebelum menulis CSS baru.

## Grafik dua skala di satu kanvas

- Jika RX vs TX berbeda sampai 10× (mis. unduh 50 Mbps vs unggah 500 Mbps), satu sumbu Y membuat garis
  kecil gepeng. Pakai **sumbu ganda**: `yRx(v)` dari `puncakRx*1.15`, `yTx(v)` dari `puncakTx*1.15`,
  nilai RX dicetak di kiri dan TX di kanan tiap gridline, satuan "Mbps" di bawah.
- Gambar seri unggah **dulu** dengan isian tipis (`rgba(...,.10)`) lalu unduh di atasnya — kalau terbalik,
  isian unggah menutupi garis unduh.
- Legenda wajib menyebut skala berbeda: `60 sampel terakhir · skala kiri unduh, kanan unggah`.
- Chart yang belum cukup data menggambar teks `mengumpulkan data…` di kanvas; pastikan label ini tidak
  bertabrakan dengan label sumbu (gambar teks terakhir setelah semua isian).
- Garis jangan `lineTo(w - 40)` melewati kotak plot: beri padding kiri ~38 px untuk tick, kanan ~40 px.

## Header & mobile 390 px

- Dengan judul + pil status + tombol akses + gear, `h1` terpotong elipsis. Di ≤560 px: jadikan tombol
  akses ikon saja (`font-size:0` + `::before{content:"📐"}`), sembunyikan maskot mini, kecilkan pil status.
- Tombol ber-`style` inline di markup lama wajib ditimpa dengan `!important` atau selektor spesifik.
- Maskot animasi berbadan hitam butuh panggung radiasi terang (`::before` radial `#e6f8ff→#20394e`),
  kalau tidak siluet hilang di kartu gelap/terang; jangan taruh di atas pemandangan gelap tanpa panggung.

## Verifikasi

- `luber horizontal 0 px` di 1440 dan 390, `galat konsol: tidak ada`, jumlah kanvas benar.
- Baca nilai teks dari DOM (`page.eval_on_selector_all('.m .lb','e=>e.map(x=>x.innerText)')`) sebelum percaya
  label yang tampak di tangkapan layar — gambar kecil sering membuat "Unggah" terbaca "Unggan".
- Tunggu data masuk (4–5 dtk setelah load) sebelum menilai daftar kosong atau grafik datar.
