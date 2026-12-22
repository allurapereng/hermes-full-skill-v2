# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Engine: `nuclei -version` → `Nuclei Engine Version: v3.4.10`.
- Skala template: tag `exposure` 1.584 · tag `cve` 4.979 · folder `http/cves` 2.000.
- Validasi: `nuclei -validate -t http/exposures/configs/laravel-env.yaml` → `All templates validated successfully`.
- Bukti temuan NYATA pada lab lokal (`.env` di :8890): `[laravel-env] [http] [high] http://127.0.0.1:8890/.env [paths="/.env"]`, exit 0.
- Kontrol negatif: berkas `.env` dihapus → hasil kosong (dicatat di jebakan).
