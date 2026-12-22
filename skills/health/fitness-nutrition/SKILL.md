---
name: fitness-nutrition
description: 'Use when planning workouts, macros and body metrics.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [fitness, nutrition, wger, usda, calculators]
triggers:
  - "cari latihan/muscle group di wger"
  - "hitung BMI, TDEE, 1RM, macro split"
  - "kalori/protein makanan dari USDA FoodData Central"
dependencies:
  - "wger API https://wger.de/api/v2/ (baca tanpa auth)"
  - "USDA FoodData Central (butuh API key data.gov)"
  - "scripts/body_calc.py, scripts/nutrition_search.py (stdlib)"
metadata:
  hermes:
    category: health
---

# Fitness & Nutrition

Dua sumber data gratis plus kalkulator offline: **wger** (database latihan, ratusan
gerakan dengan otot/alat) dan **USDA FoodData Central** (komposisi pangan). Kalkulator
BMI, TDEE (Mifflin-St Jeor), 1RM (Epley/Brzycki/Lombardi), macro split, dan body fat
(Navy) ada di `scripts/body_calc.py` tanpa dependensi.

## When to use

- User minta contoh latihan untuk otot/alat tertentu, atau detail sebuah gerakan.
- User minta angka kalori/protein/karbohidrat sebuah bahan makanan atau rencana makan.
- Perlu estimasi BMI, TDEE, body fat, 1RM, atau pembagian makro untuk cutting/bulking.

Bukan untuk: diagnosis atau terapi medis, interaksi obat, atau kondisi klinis -> arahkan ke tenaga kesehatan; resep obat/suplemen dosis klinis -> bukan cakupan; data kesehatan pribadi dari perangkat (Withings/HealthKit) -> skill konektor masing-masing.

## Langkah kerja

1. Tentukan jenis pertanyaan: latihan (wger), pangan (USDA), atau angka (script).
2. wger: `GET https://wger.de/api/v2/exercise/search/?term=<kata>&language=english`
   (parameter `term`, bukan `query`). Untuk daftar/filter pakai
   `GET /api/v2/exercise/?muscles=<id>&language=2&status=2` — `status=2` hanya gerakan
   yang sudah disetujui, `language=2` bahasa Inggris.
3. USDA: `GET https://api.nal.usda.gov/fdc/v1/foods/search?query=<kata>&api_key=$FDC_KEY`
   lalu `GET /fdc/v1/food/<fdcId>` untuk detail. Data per **100 g**; kalikan ke porsi nyata.
4. Kalkulator: `python scripts/body_calc.py` (BMI/TDEE/1RM/makro). Masukkan berat (kg),
   tinggi (cm), umur, jenis kelamin, aktivitas.
5. Verifikasi kewajaran: TDEE dewasa umumnya ~1500-3500 kkal; BMI <18.5/25/30 sesuai
   kategori; 1RM tidak dihitung dari set >10 reps.

## Contoh

```bash
curl -s "https://wger.de/api/v2/exercise/search/?term=bench+press&language=english" | jq '.suggestions[0:3]'
curl -s "https://api.nal.usda.gov/fdc/v1/foods/search?query=chicken%20breast&api_key=$FDC_KEY" | jq '.foods[0].foodNutrients'
python scripts/body_calc.py --weight 75 --height 178 --age 30 --sex m --activity 1.4
```

## Edge case

- **wger**: endpoint `exercise/search` memakai `term` dan `language=english`; endpoint daftar memakai `language=2`. Tanpa filter bahasa, hasil bisa campur banyak bahasa.
- **wger unverified**: tanpa `status=2` gerakan kiriman pengguna ikut muncul.
- **wger paginasi**: `limit`/`offset`, default 20, `limit` maksimal 999. Field tak dikenal di endpoint tulis dibuang tanpa error (tetap 200/201) — cek body, bukan status.
- **wger rate limit**: endpoint ingredient dibatasi; lewat batas -> `429`, tunggu.
- **USDA**: butuh API key (data.gov). Panduan API (2026-12-21) menyebut **1.000 request/jam per IP**; lewat batas -> key diblokir sementara 1 jam. `DEMO_KEY` jangan diandalkan untuk batch.
- **USDA per 100 g**: porsi 150 g = kalikan 1,5; jangan sajikan angka per 100 g sebagai per porsi.
- **BMI** tidak membedakan otot vs lemak; atlet bisa BMI tinggi tanpa masalah.
- **Body fat Navy** estimasi ±3-5%; DEXA lebih presisi. **1RM** meleset di atas 10 reps.
- Data pangan bisa beda antar `dataType` (Foundation vs SR Legacy vs Branded); sebutkan dataset yang dipakai.

## Guardrail

- Bukan nasihat medis: jangan mendiagnosis, jangan mengubah dosis obat, jangan menjanjikan hasil.
- Jangan mengarang angka nutrisi; kalau lookup gagal, bilang gagal dan minta bahan/porsi yang lebih spesifik.
- Selalu sebut basis per 100 g dan asumsi porsi; tampilkan rumus yang dipakai.
- Jangan mencampur satuan (lb vs kg, cm vs inci); konversi dulu, sebut satuannya.
- User dengan kondisi medis, hamil, atau anak-anak: sarankan konsultasi profesional, jangan beri target defisit agresif.

## Kriteria selesai

- Ada keluaran nyata: daftar gerakan dengan otot/alat, atau nutrisi per 100 g (kcal, protein, fat, carbs), atau angka kalkulator.
- Angka sudah dicek kewajaran dan satuannya disebut.
- Asumsi (porsi, aktivitas, rumus) ditulis di jawaban.
- Untuk lookup gagal: error asli dilaporkan dan langkah berikutnya jelas.

## Sumber

- https://wger.de/api/v2/schema/redoc (dibuka 2026-12-21) — paginasi `limit`/`offset` (default 20, maks 999), filter + `ordering`, field asing dibuang saat write, rate limit per user/IP -> 429.
- https://fdc.nal.usda.gov/api-guide.html (dibuka 2026-12-21) — kunci data.gov wajib, batas 1.000 request/jam per IP, blokir 1 jam bila lewat, endpoint search + detail.
