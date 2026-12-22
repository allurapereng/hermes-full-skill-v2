# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint` (0 masalah, 0 benturan).
- Uji tembak: pemicu 5/5 · mirip 3/3 tidak terpilih (mirip dijawab hx-web-audit-aksesibilitas, vps-full-backup, vps-housekeeping-and-resource-audit).
- Eksekusi kering NYATA di direktori uji: 3 MB log + 500 KB `.tmp` berumur 3 hari.
  Sebelum 3.428 KB → `: > besar.log` + `find -mtime +2 -delete` → sesudah 4 KB (turun 99,9 %).
  Berkas log tetap ada dengan inode sama (0 byte), bukan hilang — membuktikan aturan truncate.
- Uji kasus salah: direktori kosong → hitungan tetap, tanpa galat.
- Token budget: SKILL.md 3,1 KB + 2 rujukan.
