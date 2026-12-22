# Dork pustaka skill (grep, bukan mesin pencari)

Cari benturan sebelum menulis; jalankan dari `/root/.hermes/skills`.

1. Nama hampir sama: `ls | grep -i '<kata>'`
2. Deskripsi memuat kata kunci: `grep -ril 'kata-kunci' --include=SKILL.md . | head`
3. Deskripsi tanpa kata kerja: `grep -rh "^description:" --include=SKILL.md . | grep -vc 'Use when'`
4. Deskripsi kepanjangan: `grep -rh "^description:" --include=SKILL.md . | awk 'length>60'`
5. Skill tanpa bagian bukti: `grep -rL '^## Kriteria bukti' --include=SKILL.md .`
6. Skill tanpa rujukan: `grep -rL '^## Rujukan' --include=SKILL.md .`
7. Frontmatter rusak: `python3 /root/bugbounty/tools/yaml_check.py --laporan`
8. Benturan routing: `python3 /root/bugbounty/tools/skill_lint.py --benturan`
9. Skill tipis: `find . -name SKILL.md -size -1k`
10. Provenance hilang: `find . -name SKILL.md -execdir test ! -f provenance.md \; -print`
11. Pemicu generik: `grep -rh "^description:" --include=SKILL.md . | grep -E 'Use when (kerja|tugas|membantu)'`
12. Sisa bahasa asing: `grep -rniE '\b(write|create|run the|follow these)\b' --include=SKILL.md . | head`
