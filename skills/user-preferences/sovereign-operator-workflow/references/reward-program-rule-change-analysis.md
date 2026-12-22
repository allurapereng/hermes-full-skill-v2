# Menilai perubahan aturan program reward — cara yang operator terima

Kelas tugas: operator menempel pengumuman resmi sebuah program (perubahan fee, sistem
insentif, jadwal) dan bertanya *"ada yang perlu diubah gak sama bot kita"* atau
*"jelasin ke gue maksudnya"*.

Teguran yang memicu catatan ini (Nuxaris, Sep 1 2026):
*"Emang aturan itu tadi udh lu baca maksudnya??"* — operator menempel ulang teks aslinya
karena analisis pertama salah fokus, lalu setelah diperbaiki ia menempel **info tambahan**
yang lagi-lagi membalik kesimpulan.

## Kesalahan yang harus dihindari

**1. Menghitung ROI hanya dari mekanisme yang paling gampang diangkakan.**
Pengumuman Nuxaris memuat undian mingguan (angka jelas: 10 pemenang × 1.000 CC) DAN
klausa tanpa angka: *"Every point accumulated since the start will count for something.
We are preparing the launch of our token."* Analisis pertama hanya menghitung undian →
rekomendasi "stop". Setelah klausa token dibaca, hadiah utamanya justru **alokasi token**,
dan biaya fee = tiket masuk ke sana. Rekomendasi berubah jadi "farming hemat".

**2. Melewatkan klausa yang MENIADAKAN biaya.**
Info lanjutan berbunyi *"charged at 0% by Nuxaris, **with no bandwidth cost for users**"*.
Ada **dua** biaya berbeda dan keduanya nol di rute baru:
- "0% by Nuxaris" = biaya jasa platform (untuk Premium ini sudah lama 0%, **bukan hal baru**)
- "no bandwidth cost" = **fee on-chain 3,8 CC per bridge HILANG** ← ini yang baru

Membedakan dua istilah yang terdengar mirip inilah yang diminta operator saat bertanya
"maksudnya gimana". Salah baca di sini membuat seluruh hitungan biaya tidak relevan.

**3. Mengabaikan klausa yang menguntungkan operator.**
Jangan hanya melaporkan biaya & risiko. Yang wajib disebut karena itu uang/nilai nyata:
timer langganan tidak berjalan selama layanan dijeda, bonus 1 bulan Premium gratis,
dan **refund untuk akun yang sudah bayar tapi nol transaksi** (harus buka tiket).
Refund ini bahkan bisa langsung ditindaklanjuti operator.

**4. Menyimpulkan asumsi lama masih berlaku.**
Bandingkan langsung "sebelum vs sesudah" dalam tabel, dan sebut eksplisit model kerja lama
mana yang **mati**. Nuxaris: model "1 modal muter ke N akun" tidak jalan lagi karena setiap
akun kini harus punya saldo sendiri untuk bayar fee.

## Hitungan yang membuat rekomendasi berbasis data

**Harga 1 poin vs nilai 1 poin** — dua angka ini yang mengubah debat jadi keputusan:

```
harga 1 poin = biaya per aksi yang menghasilkan poin      (fee per bridge)
nilai 1 poin = potCc / projectedWeekPoints                (dari endpoint pot)
```

Nuxaris Sep 1: harga 3,8 CC vs nilai 0,32 CC = **rugi 12×**. Simulasi mengejar rank-10
(≈350 poin) = biaya 1.330 CC vs hadiah maksimum 1.000 CC → **rugi walau MENANG**.
Ini yang membuat "tunggu" jadi kesimpulan berbukti, bukan perasaan.

**Fee flat vs fee persen** — kalau fee bersifat FLAT, ukuran transaksi mengubah
persentasenya secara drastis dan bisa membalik strategi yang sudah jalan:

```
fee flat 3,8 CC:  transaksi $11 → 32%   ·   transaksi $120 → 3,2%
```

Konsekuensi: pembatas ukuran transaksi (mis. hard-cap 80% + random kecil) yang tadinya aman
justru **merugikan**. Aturan baru: transaksi **sesedikit mungkin dengan nilai sebesar mungkin**.

## Info dari teman operator = petunjuk, bukan fakta final

Operator sering meneruskan info dari temannya. Perlakukan sebagai hipotesis, verifikasi ke API.
Kasus Sep 1: teman bilang *"top LB 1-10, pot 10k CC, per orang 1000 CC"*. Data live:
`/rewards/leaderboard` **memang ada** (mekanisme benar), tapi `/rewards/pot` menunjukkan
`projectedCc` 4.692 — bukan 10.000.

Cara melapor: akui bagian yang benar, koreksi angkanya dengan data, **dan sebutkan bagian yang
masih belum bisa dipastikan** (di sini: undian-berbobot vs top-10 murni — adanya endpoint
leaderboard mendukung versi teman, tapi tidak ada bukti definitif). Jangan memilih salah satu
tanpa bukti hanya supaya jawaban terdengar tegas.

## Selalu jawab eksplisit pertanyaan skala multi-akun

Operator hampir selalu menanyakan *"kalau gue garap banyak akun kayak kemarin, semua jalan
normal gak?"*. Jawab **YA/TIDAK** + angka biaya per akun per hari, bukan teori.

Contoh format yang diterima:
```
TIDAK. Tiap akun kini butuh saldo sendiri untuk fee.
7 akun × 2 bridge/hari × 3,8 CC = 53 CC/hari (≈ Rp 110.000/hari)
Di rute baru (fee nol): jumlah akun tidak lagi dibatasi modal.
```

## Verifikasi kondisi nyata sebelum menyarankan apa pun

Sebelum menyarankan jalan/tunggu, cek saldo tiap akun terhadap ambang minimum
(`providerMin + fee`). Sep 1: semua akun < 1,3 CC sementara satu bridge butuh 3,8 CC —
**tidak ada satu akun pun yang mampu satu transaksi**. Fakta ini lebih meyakinkan daripada
argumen ekonomi apa pun, dan menjadikan "tunggu" keputusan berbasis data.

Gunakan probe **read-only** (login → baca saldo/poin/quest → tidak menulis file, tidak
menyalakan bot). Perhatikan rate limit auth: jeda 2,5 detik antar akun membuat 4 dari 7 akun
kena 429; pakai ≥10 detik atau probe per-akun.

## Konversi ke rupiah wajib pakai harga live

Ambil harga token real-time (CoinGecko/exchange) sebelum menyebut angka rupiah. Harga dari
ingatan/sesi lama membuat operator salah membaca kondisi dana — pernah terjadi: 0,14 SOL
dilaporkan Rp 2.312 padahal nyatanya Rp 188.000.

## Kerangka laporan

1. Angka real (harga live + biaya per aksi dalam token & rupiah)
2. Per-klausa: apa artinya, mana yang **baru** vs yang sudah berlaku
3. Dampak ke bot: apa yang rusak/mubazir kalau dinyalakan apa adanya
4. Dampak ke modal: biaya per akun per hari, berapa lama modal bertahan
5. Klausa yang menguntungkan operator
6. Harga poin vs nilai poin → verdict
7. Jawaban eksplisit pertanyaan multi-akun
8. Yang belum bisa dipastikan (jangan dikarang)
9. Opsi + rekomendasi, lalu **tunggu perintah** — jangan eksekusi patch besar tanpa "GAS"
