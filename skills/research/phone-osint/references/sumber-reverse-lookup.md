# Sumber reverse lookup — pola URL teruji

Status diukur dari VPS ini (2026-12-14). Jangan tebak format URL: pakai pola di bawah, lalu buka halamannya dan baca field-nya. Aturan tetap: broker = LEAD bukan bukti; semua klaim butuh sudut kedua.

## 0. Urutan kerja yang hemat waktu
1. Prefix registry → tentukan alokasi, rate center, operator prefix (fakta alokasi, bukan lokasi orang).
2. CyberBackgroundChecks → nama + umur + riwayat alamat + kerabat (paling banyak data terbuka).
3. Dua broker lagi (SearchPeopleFree, USPhonebook) → cek apakah nama yang sama muncul dari dataset lain.
4. Papan spam (800notes, tellows, whocallsme) → apakah pernah dilaporkan.
5. Pivot: pakai nama hasil langkah 2 ke mode `/name` dan `/address`, lalu cek catatan publik resmi (properti, koran, komunitas) sebagai sudut non-broker.

## 1. CyberBackgroundChecks (paling produktif — tanpa login)
```
https://www.cyberbackgroundchecks.com/phone/<npa>-<nxx>-<xxxx>      # 618-303-7011
https://www.cyberbackgroundchecks.com/phone/<10digit>                # 6183037011
```
Keduanya berfungsi; format berpemisah lebih mudah dibaca mata.

Yang PUBLIK di halaman hasil: nama lengkap + alias, umur, alamat sekarang (`Lives at`), riwayat alamat, daftar nomor lain milik orang itu + operatornya (label `LandLine/Services - <operator>`), kerabat (`Related to`), asosiasi, dan jumlah rekaman tersembunyi (`[N] more...`). Yang DI BALIK BAYAR: `VIEW DETAILS` (riwayat alamat/telepon/email penuh, businesses), pencarian social profile (dijual ke PeopleFinders — link `/wam-pro-max/click?...`).

Mode pivot yang berguna untuk langkah 5:
```
/name/<nama-depan-nama-belakang>      /address/<no-jalan>/<kota>/<neg-st>      /email/<alamat>
```

Jebakan: halaman hasil memuat link afiliasi bertanda tangan (`wam-pro-max/click?ticket=...`) — JANGAN dianggap temuan; itu iklan. `Opt-out signals not detected` = situs tidak menghormati sinyal privasi browser, sekadar catatan.

## 2. Broker pendamping
```
https://www.searchpeoplefree.com/phone-lookup/<10digit>     # tampil nama + umur + kerabat (pernah menampilkan salah satu pemilik)
https://www.usphonebook.com/<npa>-<nxx>-<xxxx>              # nama + nomor terkait
https://www.whitepages.com/phone/1-<npa>-<nxx>-<xxxx>       # nama DISEMBUNYIKAN (placeholder 'Ownersname'), tapi spam-risk & tipe saluran terbuka
https://www.whitepages.com/phone/1-<npa>-<nxx>?page=<n>     # halaman PREFIX: operator, rate center, ZIP, jumlah nomor di prefix
https://peoplesearch.com/person/<pid>                       # profil orang: alamat sekarang + riwayat + kerabat; sebagian di balik langganan
https://www.reunion.com/  · mylife.com                      # profil gaya biografi (umur, kota, politik/agama) — sering basi, grade rendah
```

## 3. Papan spam / pelaporan
```
https://www.800notes.com/Phone.aspx/1-<npa>-<nxx-xxxx>      # 404 = belum pernah dilaporkan (bukan error) — catat sebagai "nol laporan"
https://www.tellows.com/num/<npa>-<nxx>-<xxxx>   https://whocallsme.com/Phone-Number.aspx/<10digit>
```
Bug bounty bukti: Whitepages menaruh penghitung spam langsung di halaman nomor (`0 times in 30 days`) — itu cepat dan jujur, lebih baik daripada menyimpulkan dari halaman 404.

## 4. Fakta alokasi (bukan lokasi orang)
- Halaman prefix Whitepages (di atas) = operator + rate center + county, cukup untuk grade LIKELY.
- Registri resmi (NANPA/NPA-NXX) menang atas broker, tapi situsnya sering ber-captcha; kalau tidak bisa dibuka, tulis "tidak bisa dibuka" dan jangan direkonstruksi dari ingatan.
- Untuk negara lain: pakai tabel regulator nasional (Indonesia: Kominfo/BRTI → lihat `numbering-plan-indonesia.md`).

## 5. Catatan publik non-broker (sudut kedua yang sah)
Koran lokal, buku sejarah kotamadya, arsip genealogi, grup komunitas, direktori usaha, pengadilan/properti. Ini yang membuat klaim broker naik dari Possible → Probable, karena sumbernya bukan scraper yang sama.

## Jebakan lintas sumber
- Tiga broker yang menulis hal sama BUKAN tiga sumber — datanya dari ekor yang sama; hitung sebagai satu kecuali ada bukti upstream berbeda.
- Tipe saluran bisa bentrok (wireless vs landline) dan carrier bisa bentrok karena nomor diport; tulis DISPUTED, jangan pilih yang paling enak dibaca.
- Umur bentrok = tanda nomor dipakai bergantian beberapa orang (keluarga/pemakai lama). Perlakukan nomor bergilir sebagai satu-satunya atribusi tunggal = rapuh.
- Riwayat alamat memuat alamat orang LAIN (kerabat) — jangan campur alamat kerabat sebagai alamat pemilik.
- Jangan pernah mengarang nilainya: kalau field hanya ada di balik bayar, tulis "di balik bayar", bukan diisi dari ingatan.
