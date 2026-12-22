# Verifikasi

- Frontmatter: lolos `yaml_check` (1109/1109) dan `skill_lint` 0 masalah.
- Uji tembak: pemicu 5/5 · mirip 3/3 tidak terpilih (dijalankan 2 putaran setelah deskripsi dipertajam).
- Eksekusi kering NYATA di repo sementara: `git add satu.txt` → commit `feat(demo): …` → `git add dua.txt` → commit `docs(demo): …`.
  Bukti: `git show --stat HEAD` = hanya `dua.txt`, `git log --oneline` = dua commit terpisah, `git status -sb` = `## master` bersih.
- Cek rahasia diuji dengan pola `PRIVATE KEY|ghp_|AIza` pada diff kosong → keluaran kosong (sesuai harapan).
- Token budget: SKILL.md 3.543 B + 2 rujukan.
