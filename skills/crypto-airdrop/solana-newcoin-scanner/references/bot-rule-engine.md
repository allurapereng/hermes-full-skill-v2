# Mesin aturan bot tembak (filter beli → trailing → keluar)

Berlaku untuk bot yang membaca panel pemindai (`/api/data`) lalu menembak sendiri.
Semua aturan di bawah ini lahir dari bug nyata yang membuat bot membeli koin yang
seharusnya ditolak, atau menahan posisi yang seharusnya sudah dijual.

## 1. Data tidak terbaca = TOLAK, bukan lewati

Setiap syarat filter yang bisa menghasilkan `None` (holder, momentum, skor, audit,
mcap) wajib menolak sinyal saat nilainya kosong. Pola `if x is None: lanjut` membuat
koin tanpa data justru paling mudah dibeli — API gagal pada koin baru, dan koin baru
adalah target utama bot. Tulis alasannya di log (`"holder tidak terbaca → tolak"`)
supaya bisa diaudit.

## 2. Momentum harus jendela pendek, bukan persen sejak rilis

`pct_since_launch = mcap/(1+h24)` tetap positif setelah pump selesai — koin yang naik
70% lalu turun 24% masih lolos syarat "wajib naik 1%". Dasar yang benar, berurutan:

1. delta snapshot sendiri (mis. mcap sekarang vs ~60 detik lalu),
2. `priceChange.m5`,
3. `priceChange.h1` (paling akhir, hanya bila dua di atas tidak ada).

Kalau durasi snapshot belum cukup, pakai m5 — jangan pakai h24 sebagai pengganti.
Verifikasi ulang tepat sebelum tembak lewat endpoint cepat (`/api/cek?ca=`) dengan
cache pendek (≤15 detik); jangan percaya angka dari putaran pemindaian sebelumnya.

## 3. Stop loss: normalisasi tanda

UI setelan sering mengirim angka positif (`15`) padahal aturan internal memakai
negatif (`-15%`). Muat sebagai `if sl > 0: sl = -abs(sl)` di lapisan setelan, bukan
di dalam perbandingan. Setelah mengubah apa pun di jalur SL, uji dengan posisi nyata:
buat satu posisi, turunkan harganya, pastikan benar-benar tertutup dan alasannya
tercatat.

## 4. Trailing step: simpan `puncak_pct` dan `step`

Puncak persen menentukan step (10% → step 1 … 50% → step 5, kelonggaran 4 step).
Keluar ketika harga turun lebih dari kelonggaran di bawah step puncak.

Pitfall yang senyap: `store.perbarui_banyak()` dengan urutan parameter tertukar
(`(pid,harga,pct,puncak,step,t)` vs SQL `(harga,pct,puncak,step,t,pid)`) membuat
`pct` selalu 0 dan `puncak_pct` tidak pernah tersimpan — trailing mustahil jalan
tapi tidak ada error. Setiap kali menyentuh fungsi update massal, buka satu posisi
terbuka dan pastikan `pct`/`puncak_pct` bergerak.

## 5. Dua pintu keluar tambahan

- **Tidak bergerak**: kalau dalam N detik (mis. 300) puncak belum menyentuh target
  (mis. 30%), jual semua. Modal mati di koin datar lebih mahal daripada peluang yang
  hilang.
- **Beli ganda**: sebelum menerima sinyal, cek DB apakah mint itu sudah punya posisi
  terbuka. Bot dan tombol manual bisa menembak bersamaan.

## 6. Kuota API pasar dipakai bersama

Panel live, verifikasi beli, dan fallback harga memakai sumber yang sama (Dexscreener
±300 req/menit). Kalau satu loop menarik 400 koin tiap 3 detik (±1.400 req/menit),
verifikasi beli akan gagal dan koin sehat ikut dilewati.

- Satu gerbang untuk semua panggilan: jarak minimum antar-request + retry 3×.
- Live panel lebih lambat daripada tampilan (mis. data 6 detik, angka di layar 1 detik).
- Cache per-CA pendek (15 detik) untuk endpoint verifikasi.
- Fallback: koin baru/ tanpa indeks tidak muncul di `/latest/dex/tokens/<mint>` →
  ambil dari `/latest/dex/pairs/solana/<pool>`.

## 7. Panel publik vs panel admin

Tampilan hasil (winrate, riwayat, posisi) boleh publik; setelan wajib di balik login.
Jalankan proses publik terpisah yang login sendiri ke proses admin memakai sandi dari
berkas mode 600, supaya mengubah UI publik tidak perlu me-restart bot.
Uji dengan dua perintah: `GET /api/publik` → 200 tanpa sesi, `POST /api/setelan` → **401**
(bukan 404 — 404 berarti rute admin tidak terpasang, bukan terlindungi).

## 8. Panel di bawah prefiks proksi

Halaman yang memakai URL absolut (`fetch('/api/...')`, `href="/"`) akan menunjuk ke akar
domain saat dipasang di `/bot/`. Suntikkan shim setelah `<head>` yang membelokkan
`fetch`, `XMLHttpRequest.open`, dan `a[href^="/"]` ke prefiks panel.

Template HTML yang memuat ekspresi Python (`{x:.0f}`, `{a if b else c}`) mudah
menghasilkan JS tidak valid. Setelah mengedit, ekstrak blok `<script>` dan jalankan
`node --check` — jangan menunggu sampai halaman kosong di browser.
