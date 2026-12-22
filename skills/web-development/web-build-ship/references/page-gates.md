# Gerbang halaman: cara ukur dan angka lapangan

## 1. Kontras terukur (WCAG 2.1)

Rumus: `L = 0.2126R + 0.7152G + 0.0722B` dengan tiap kanal di-linear-kan
(`c/255 ≤ 0.03928 ? c/12.92 : ((c/255+0.055)/1.055)^2.4`), rasio
`(L_terang+0.05)/(L_gelap+0.05)`. Ambang: **4,5:1** teks normal, **3:1** teks
besar (≥24 px, atau ≥18,66 px bold).

Verifikasi silang di mesin ini (JS alat vs hitungan Python terpisah) menghasilkan
angka yang sama sampai 2 desimal: `#6b7a90` di atas `#f4f6fb` = **4,04** (gagal),
`#334155` di atas `#f4f6fb` = **9,58** (lulus).

Kasus nyata yang ditemukan alat ini di panel sendiri:

| Halaman | Simpul diperiksa | Gagal | Terburuk |
|---|---|---|---|
| `/mikrotik` (panel VPS, 1440 px) | 1.692 | **692** | tautan `📐 REDAMAN` = **1,08** (putih di atas putih) |
| `/trade` (1440 px) | 165 | 7 | `+0.00` = 3,21 |
| halaman kontrol (kontras tinggi) | 2 | 0 | — |

Angka 1,08 itu bukan salah ukur: elemen `a` berwarna `rgb(232,238,252)` dan latar
terdekat `rgba(244,246,251,0.86)`; tidak ada gradien di jalur induknya.

## 2. CLS

`PerformanceObserver({type:'layout-shift', buffered:true})`, jumlahkan
`entry.value` bila `hadRecentInput === false`. Gerbang: ≤0,1.

Angka lapangan:

| Halaman | 1440 px | 390 px | Sebab |
|---|---|---|---|
| `/mikrotik` (panel live) | 0,0946 | **0,499** | tabel diisi ulang tiap 2–5 detik |
| `/trade` | 0,003 | 0,038 | render tabel posisi |
| kontrol statis | 0 | 0 | — |

Pelajaran: dashboard live **tidak bisa** memakai CLS 0,1 sebagai gerbang keras
tanpa memberi tinggi tetap pada wadah. Untuk halaman statis, 0,1 wajib.

## 3. LCP

`largest-contentful-paint` (buffered). Diukur dari VPS ke localhost: 96–140 ms.
Diukur ke URL publik yang sama (`https://data-bot.my.id/mikrotik/`): **1.572 ms**
(1440 px) dan 1.380 ms (390 px). Selisih 10× ini sebabnya LCP dari localhost
hanya dicatat sebagai perkiraan, bukan gerbang.

## 4. Byte

Sumber byte: `request.sizes()["responseBodySize"]` (ukuran terkirim, yaitu
terkompresi bila server memakai gzip/brotli). Contoh nyata:

| Halaman | HTML | CSS | JS | IMG | DOM |
|---|---|---|---|---|---|
| `/mikrotik` | 14,7 KB | inline | inline | 0 | 2.541 |
| `/trade` | 66,6 KB | inline | inline | 0 | 3.366 |
| `data-bot.my.id/mikrotik` | 16,3 KB | inline | inline | 0 | 145 → 2.541 setelah data masuk |

Catatan: halaman yang menginline CSS/JS akan melaporkan 0 KB untuk CSS/JS —
itu benar (tidak ada permintaan terpisah), tapi byte-nya masuk ke HTML.

## 5. Overflow

`document.documentElement.scrollWidth - clientWidth > 0` = luber. Alat ini juga
menyebut pelakunya (elemen dengan `right > innerWidth`). Kontrol negatif:
`div#g` selebar 1600 px pada viewport 390 px terdeteksi luber **1.210 px** —
jadi gerbang ini benar-benar menyala, bukan selalu lulus.

Kesalahan yang paling sering: `white-space:nowrap` pada wadah berisi teks panjang,
`min-width` tabel, dan `grid-template-columns` dengan kolom `auto` yang menolak
mengecil. Perbaikan: `min-width:0` pada anak grid/flex + `overflow-wrap:anywhere`.

## 6. Respons buruk

Alat mencatat status ≥400 per permintaan (kecuali `favicon.ico`) dan **tidak**
menghitung ulang pesan konsol "Failed to load resource", supaya satu 404 tidak
dilaporkan dua kali dan favicon tidak menggagalkan rilis.
