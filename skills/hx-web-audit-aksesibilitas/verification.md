# Verifikasi

- Frontmatter: lolos `yaml_check` dan `skill_lint` 0 masalah.
- Uji tembak: pemicu 5/5 · mirip 3/3 tidak terpilih.
- Dua tool hantu ketahuan dan diperbaiki: `node:require('playwright')` tidak ada di VPS ini → diganti Playwright Python venv; browser bawaan Playwright tidak terunduh → `executable_path="/opt/google/chrome/chrome"`.
- Eksekusi kering NYATA pada HTML cacat (`/root/.hermes/cache/scratch/uji-a11y/index.html`, server 127.0.0.1:8791 HTTP 200):
  keluaran `[{"t":"BUTTON","n":""},{"t":"IMG","alt":null},{"t":"INPUT","n":""},{"t":"A","n":"link"},{"t":"BUTTON","n":"tutup"}]`
  → skrip menandai `BUTTON` dan `INPUT` tanpa nama serta `IMG` tanpa `alt`. Kontrol positif: tombol `aria-label="tutup"` dan tautan berteks lolos.
- Token budget: SKILL.md 4.1 KB + 2 rujukan.
