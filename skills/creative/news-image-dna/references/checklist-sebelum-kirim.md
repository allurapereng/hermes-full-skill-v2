# Checklist sebelum kirim

## Checklist sebelum kirim

- [ ] 13 kartu (atau 12 + lead) — bukan 8
- [ ] tiap kartu ≥235×250 px, ilustrasi (bukan foto) mengisi 1/3 atas
- [ ] ringkasan 1–2 kalimat per kartu, diambil dari wire hari itu (bukan dikarang)
- [ ] briefs 22–38, dua kolom, bernomor lanjut dari kartu
- [ ] 5–6 angka di kolom kanan atas, tiap angka bisa dilacak ke ceritanya
- [ ] peta dengan pin sejumlah nomor (13–38), bukan 9
- [ ] ticker timestamp + footer date-check + definisi status
- [ ] entry.png 1024×1024 ≤1 MiB, dua build byte-identik, 0 spill/0 elipsis
- [ ] data 37 cerita hidup di modul yang **diketik sesi** (`tools/data*.py`), bukan `gen/*.json` hasil skrip —
      hasil generator ikut di-commit membuat baris `absent` dan gate transkrip jatuh ke ~17% walau halamannya benar
      (aturan lengkap + angka perbaikannya: skill `earn-makefun`, §d4 butir 6 — pindahkan data ke modul yang
      diketik sesi, keluarkan `gen/*.json` dari commit; 17,4% → 97,2% dengan halaman byte-identik)

