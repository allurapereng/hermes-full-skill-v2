# Skor kesiapan koin & kurva awal pump.fun

Dipakai oleh panel deploy untuk menjawab "kenapa koin saya tidak dilirik"
dengan data, bukan opini. Semua pemeriksaan objektif dan bisa diulang.

## Bobot penilaian (total 100)

| Aspek | Bobot | Cara menilai | Nilai penuh bila |
|---|---|---|---|
| Logo | 20 | unduh URL, ukur dengan PIL: `min(w,h)`, rasio `min/max` | ≥400 px dan rasio ≥0,85 |
| Deskripsi | 20 | `len(re.findall(r"\w+", teks))` | ≥20 kata, bukan ALL CAPS |
| Akun X | 15 | `^@?[A-Za-z0-9_]{2,15}$` atau `https://x.com/...` | format sah |
| Website | 15 | GET dengan timeout 12 dtk, ikuti redirect | status <400 |
| Telegram | 10 | `^(https?://)?(t\.me|telegram\.me)/...` | format sah |
| Nama | 8 | panjang 3–32, bukan `test/coin/token` | khas dan pendek |
| Simbol | 7 | `^[A-Z0-9]{2,8}$` | huruf/angka saja |
| Banner | 5 | sama seperti logo, rasio ~3:1 | terbaca sebagai gambar |

Tangga nilai: ≥85 = A, ≥70 = B, ≥50 = C, sisanya D. Tampilkan angka + warna +
pesan per aspek; angka tanpa penjelasan tidak mengubah perilaku operator.

Catatan implementasi:
- Logo/banner diperiksa dengan mengunduh isinya, bukan hanya ekstensi. Cek
  `content-type` **atau** ekstensi gambar, lalu buka dengan PIL di memori.
- Website yang mati adalah temuan, bukan detail: orang yang dikirim ke domain
  mati langsung kehilangan kepercayaan. Bedakan `tidak bisa dihubungi` (0,3)
  dari `HTTP 4xx/5xx` (0,4) dari `200` (1,0).
- Simpan brand kit dengan **merge**, bukan timpa: hanya kunci yang dikirim yang
diubah, supaya menyimpan satu field tidak menghapus sisanya.

## Kurva awal pump.fun

Konstanta: `vsol = 30 SOL`, `vtok = 1_073_000_000 token`, fee 1%.
Market cap awal = `30 / 1,073e9 × 1e9` ≈ **27,96 SOL** (bukan 30 SOL — jangan
salah menyebut angka awal di UI).

```python
masuk   = sol_dev * 0.99
k       = vsol * vtok
vsol2   = vsol + masuk
vtok2   = k / vsol2
token   = vtok - vtok2          # token diterima dev
harga2  = vsol2 / vtok2         # SOL per token setelah beli
mcap    = harga2 * 1e9          # 1 milyar supply
porsi   = token / 1e9 * 100
```

Contoh terverifikasi: dev beli **0,5 SOL** → 17.417.117 token (1,74% supply),
harga 2,889e-8 SOL, mcap 28,89 SOL. Perhatikan mcap hanya bergerak ~0,9 SOL:
angka virtual 30 SOL membuat beli kecil terlihat tidak berpengaruh. Itu jawaban
jujur untuk "kenapa dev beli 0,5 SOL tidak membuat grafik naik" — bukan alasan
untuk menambah volume palsu.

Selalu tulis di UI bahwa ini estimasi kurva dan aktivitas pembeli lain bisa
mengubah hasil; jangan tampilkan sebagai angka pasti.
