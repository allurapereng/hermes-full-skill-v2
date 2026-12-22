# Verifikasi

- Frontmatter: lolos `yaml_check` dan `skill_lint` 0 masalah.
- Uji tembak: pemicu 5/5 · mirip 3/3 tidak terpilih.
- Tool hantu diperbaiki: `glab` tidak terpasang di VPS ini → seluruh perintah diganti curl ke GitLab API dengan `GITLAB_TOKEN` + `CI_PROJECT_ID`.
- Eksekusi kering NYATA terhadap API GitLab publik:
  `GET /api/v4/projects/gitlab-org%2Fgitlab/pipelines?per_page=1` → 200 `[{"id":3223166955,"status":"running",…}]`.
  `GET …/jobs/1/trace` tanpa token → 401 (membuktikan prasyarat token untuk log, sesuai bagian Prasyarat).
- Token budget: SKILL.md 3.6 KB + 2 rujukan.
