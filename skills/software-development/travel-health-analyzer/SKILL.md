---
name: travel-health-analyzer
description: "Use when planning travel health risks and vaccinations."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [travel, health, who, cdc, vaccination, medical, itinerary]
triggers: ["health risks for my trip to Thailand", "what vaccines do I need before traveling", "build a travel health kit", "travel health card in several languages", "check destination disease risks"]
metadata:
  hermes:
    category: software-development
---

# Travel health analyzer

Menilai risiko kesehatan destinasi, daftar vaksin yang perlu didiskusikan, isi kotak obat, langkah
pencegahan, timeline persiapan, dan kartu darurat multibahasa. Semua saran harus ditinjau tenaga
medis; skill ini tidak memberi resep atau diagnosis.

## When to use

- Persiapan kesehatan sebelum perjalanan atau penilaian risiko kesehatan destinasi.
- Task melibatkan informasi risiko WHO/CDC, kotak obat perjalanan, pencegahan, atau kartu medis
  multibahasa.
- User meminta rencana kesehatan perjalanan atau analisis risiko sanitasi destinasi.
- Bukan untuk: diagnosis/pengobatan penyakit, resep obat, atau kedaruratan medis — segera rujuk ke
  layanan kesehatan. Untuk visa/imigrasi (sertifikat kuning), konfirmasi ke klinik resmi.

## Alur kerja

1. Kumpulkan profil: destinasi, tanggal, durasi, usia, kondisi kronis, obat rutin, kehamilan,
   aktivitas (hutan, gunung, air), alokasi anggaran.
2. Ambil risiko dari sumber resmi (WHO/CDC) per negara; catat tanggal akses.
3. Susun: risiko menular (🔴/🟡/🟢), keamanan pangan/air, risiko lingkungan (panas, tinggi, dingin).
4. Daftar vaksin: wajib vs disarankan vs kontraindikasi — status `completed|planned|not_required|
   contraindicated`, tanggal, booster.
5. Kotak obat & pencegahan: barang non-resep, kelanjutan obat kronis, sirup/obat anak bila perlu.
6. Timeline: hitung mundur dari tanggal keberangkatan (mis. vaksin kuning ≥10 hari sebelum).
7. Kartu darurat multibahasa (kalimat kunci + QR ke ringkasan), simpan sebagai file.
8. Cek interaksi obat: tandai bahwa daftar belum lengkap tidak berarti bebas interaksi.

## Perintah nyata

```sh
# profil perjalanan
cat > trip.json <<'JSON'
{"destinasi":"Thailand","berangkat":"2026-02-10","durasi_hari":10,
 "vaksin":[{"nama":"Hepatitis A","status":"planned","tanggal":"2026-01-20"},
           {"nama":"Typhoid","status":"planned","tanggal":"2026-01-20"}],
 "obat_rutin":["lisinopril"],"usia":34,"hamil":false,"aktivitas":["street food","pedesaan"]}
JSON

python3 - <<'PY'
import json, datetime as dt
p = json.load(open('trip.json'))
dep = dt.date.fromisoformat(p['berangkat'])
print('Destinasi:', p['destinasi'], '| H-' + str((dep - dt.date.today()).days))
for v in p['vaksin']:
    d = dt.date.fromisoformat(v['tanggal'])
    print(f"- {v['nama']}: {v['status']} · H-{(dep-d).days} · {'LEWAT' if d < dt.date.today() else 'OK'}")
if (dep - dt.date.today()).days < 10:
    print('PERINGATAN: <10 hari — cek ulang vaksin yang butuh waktu tunggu, konsultasi dokter.')
PY

curl -sL "https://wwwnc.cdc.gov/travel/destinations/list" | head -c 300
```

Format kartu darurat multibahasa (contoh):

```
[EN] I have a chronic condition. My medication list is in my bag.
[ID] Saya punya kondisi kronis. Daftar obat saya ada di tas.
[TH] ฉันมีโรคประจำตัว รายการยาของฉันอยู่ในกระเป๋า
```

## Aturan kerja

- ⚠️ Semua saran harus ditinjau tenaga medis; vaksin dan obat ditetapkan dokter.
- ⚠️ Tidak memberi resep atau diagnosis spesifik.
- ⚠️ Data risiko dari WHO/CDC bisa tertunda; sebutkan tanggal akses dan peringatan lokal terbaru.
- ⚠️ Kedaruratan: segera cari layanan medis; jangan mengandalkan skill ini.
- Bawa obat kronis cukup (plus cadangan) di kabin; bawa resep/keterangan obat.
- Pantau tekanan darah/gejala saat perjalanan bila relevan.

## Jebakan

- Vaksin butuh lead time (kuning 10 hari, rabies 3–4 dosis); timeline H-1 minggu sering terlambat.
- "Tidak ada alert" bukan berarti aman; cek tingkat penularan lokal.
- Obat rutin dengan nama dagang berbeda di negara tujuan — bawa nama generik.
- Interaksi tidak bisa disingkirkan hanya karena daftar obat belum lengkap.
- Kartu terjemahan harus diperiksa penutur asli; mesin terjemahan bisa salah istilah medis.
- Malaria: profilaksis tergantung wilayah, durasi, resistensi — dokter yang memilih.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu profil dengan tanggal berangkat <10 hari dan satu >30 hari; peringatan harus berbeda.
- Setiap rekomendasi punya tautan sumber resmi dan tanggal akses.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- [WHO — International travel and health: vaccine-preventable diseases](https://www.who.int/publications/i/item/9789240113350)
- [CDC Yellow Book — Travel Health Kits](https://cdc.gov/yellow-book/hcp/preparing-international-travelers/travel-health-kits.html)
- [CDC Travelers' Health — Destinations](https://wwwnc.cdc.gov/travel/destinations/list)
- [CDC Travelers' Health](https://www.cdc.gov/travel)
