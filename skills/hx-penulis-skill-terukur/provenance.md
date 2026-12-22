# Provenance

- URL verbatim: https://github.com/anthropics/skills
- fetch_url: https://github.com/anthropics/skills (clone `--depth 1` → `sources/anthropics-skills`)
- Commit: `c82f95bc9d46711013adb11f692bcd915f559ce0` (2026-12-04)
- Berkas sumber: `skills/skill-creator/SKILL.md`, SHA-256 `dcd4803e61e913e6fc27294184cd3a71f09f5e924ff20c8a9a20173e7b3c2bcf`
- Berkas sumber pendukung: `skills/skill-creator/scripts/quick_validate.py` (dipakai lewat jembatan), `agents/*`, `references/schemas.md`
- Lisensi sumber: Apache-2.0 (`skills/skill-creator/LICENSE.txt` disalin ke `references/lisensi-sumber.txt`)
- retrieved_at: lihat `/root/.hermes/staging/skillforge/evidence/A-anthropics/retrieved_at.txt`
- Mode: M1 (SKILL-DIRECT), grup A, T1.

## Yang diubah (100% tulis ulang, bukan terjemahan baris-per-baris)

- Alur "eval berbasis claude -p + viewer HTML" diganti alur Hermes: `hermes -z`, skor diparse, tanpa browser.
- Ditambah gerbang YAML + validator spec + kontrol negatif kebab-case yang tidak ada di sumber.
- Ditambah aturan dedup (grep pustaka) dan larangan exit-code-butuh (`run_eval.py` lulus palsu saat `claude` absen).
- Struktur disamakan dengan standar pustaka: When to use → Prasyarat → Prosedur → Kriteria bukti → Jebakan → Verifikasi → Rujukan.
- Perintah `python -m scripts.*` dipertahankan tetapi jalur dijadikan absolut agar tidak salah cwd.
