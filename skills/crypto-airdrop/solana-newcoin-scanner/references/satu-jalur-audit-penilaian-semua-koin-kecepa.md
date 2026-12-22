## Satu jalur audit + penilaian semua koin (kecepatan)
- `audit_sapu()` = SATU-SATUNYA jalur audit: 12 utas paralel, 60 koin/putaran,
  urutan `t_audit IS NULL` dulu lalu `t_audit` paling tua (adil bergilir, tidak
  ada koin terlewat). Terukur **51-60 koin / 4-10 detik**; sebelumnya 8 koin
  BERURUTAN per putaran. `audit_daftar_paksa()` + `susulan_solana()` DIHAPUS
  karena sering memeriksa koin yang sama dalam satu putaran (panggilan dobel).
- `nilai_satu()` / `nilai_skor_semua()`: skor + keyakinan (data x/4) dihitung
  untuk SEMUA koin — termasuk yang gugur sebelum gerbang utama (dulu kosong).
  `skor2.hitung()` murni hitungan, tidak menyentuh jaringan, jadi 400 koin /
  putaran ≈ 0,0 detik. Skor juga dihitung ulang di utas audit yang sama begitu
  angka audit baru tersimpan (`t_audit` + `t_skor`).

