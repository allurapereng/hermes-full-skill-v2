# 4e. Aset klaim milik operator (config bocor → audit berizin)

## 4e. Aset klaim milik operator (config bocor → audit berizin)

Alur saat operator menempel konfigurasi (`.env`, `VITE_*`) dan minta "buka celahnya" untuk host yang belum jelas miliknya:

1. **Analisis statis dulu — nol request ke host.** `VITE_*`/`NEXT_PUBLIC_*` publik by design (dibundel ke JS), jadi nilainya bukan rahasia; yang berharga adalah peta kelemahan backend yang dikonfes: `SECURE_COOKIES=false`, token disimpan di localStorage, `BASE_URL` http plaintext, `FEATURE_*` yang mengiklankan fitur belum jadi, path endpoint tersembunyi. Tulis tiap baris jadi kelas + mekanisme.
2. **Kepemilikan pasif lewat RDAP** (`https://rdap.<rir>.net/ip/<ip>`, rir mengikuti blok) → org + abuse contact. Legal dan tidak menyentuh host.
3. **Dua jalur, satu pesan.** Tanpa izin: hanya paket disclosure (draft email ke abuse/org) — tidak ada probing. Klaim eksplisit ("ini milik saya"): audit read-only di bawah. Jangan bertanya dua kali; sampaikan kedua jalur sekaligus.
4. **Urutan audit API berizin** (satu putaran penuh, tiap temuan tervalidasi 3×):
   - Peta endpoint dari tempat yang mengaku: `GET /` dan `GET /api/v1/` sering membalas daftar route + `environment: production`/versi/uptime; `/api-docs` sering terbuka tanpa auth.
   - Daftar 2–3 akun uji via inbox plus-addressed; probe mass-assignment (`role`/`tier`) di register; catat perilaku verifikasi email (aktif-langsung tanpa verifikasi = kelas tersendiri).
   - Matriks kepemilikan CRUD: A↔B untuk GET/PUT/DELETE dua arah + UUID acak sebagai kontrol — kuat/gugur ditulis dua-duanya.
   - Siklus auth: login→logout→akses dengan token lama ×3 (invalidasi logout), pakai-ulang refresh token lama, satu probe `alg:none`, konsistensi validator (aturan password yang membalas 500 bukan 400 = error-handling disclosure).
   - Rate limit: sebar percobaan password salah LINTAS akun uji, ≤4 per akun — batas "5x gagal" operator tetap dihormati sambil tetap dapat N bukti; catat ada/tidaknya 429/lockout/delay.
   - Fitur yang diiklankan config tapi 501/404 = temuan Info tersendiri (production isinya perancah) DAN tanda kelas itu tidak punya permukaan — jangan paksakan PoC di jalur mati.
5. **Honest negative wajib tertulis** (header Helmet lengkap, ownership check kuat, `alg:none` ditolak) — bagian ini menaikkan kredibilitas laporan dan menandai kelas yang sudah dijaga supaya tidak diulang.

Pitfall: "tervalidasi 3×" untuk temuan lifecycle berarti 3 loop PENUH login→logout→akses dengan login segar tiap loop — satu loop bukan bukti.

