# Provenance

- URL verbatim: https://github.com/anthropics/skills
- fetch_url: https://github.com/anthropics/skills (clone `--depth 1` → `sources/anthropics-skills`)
- Commit: `c82f95bc9d46711013adb11f692bcd915f559ce0` (2026-12-04)
- Berkas sumber: `skills/webapp-testing/SKILL.md`, SHA-256 `51b7349e77ec63b7744a6f63647e7566a0b4d2e301121cc10e8c2113af6556a2`
- Berkas sumber pendukung: `skills/webapp-testing/scripts/with_server.py` (disalin apa adanya)
- Lisensi sumber: Apache-2.0 (`skills/webapp-testing/LICENSE.txt` disalin ke `references/lisensi-sumber.txt`)
- retrieved_at: lihat `/root/.hermes/staging/skillforge/evidence/A-anthropics/retrieved_at.txt`
- Mode: M1 (SKILL-DIRECT), grup A, T1.

## Yang diubah (100% tulis ulang)

- Pohon keputusan "static vs dynamic" di sumber diganti urutan gate tegas: status → tunggu → ukur → tangkap → negatif.
- Skrip sendiri `uji_halaman.py` menggantikan contoh lepas: keluaran JSON, kode keluar, kontrol negatif, dan tangkapan layar wajib.
- Ditambah jebakan nyata VPS ini: Chrome root butuh `--no-sandbox`, browser unduhan Playwright tidak ada, favicon 404.
- Ditambah syarat `layar.png` + `judul` sebagai penangkal port tertukar dan bukti basi.
- Struktur mengikuti standar pustaka Hermes; perintah upstream `with_server.py` tetap dipakai dengan jalur jelas.
