# Dork pemilihan kandidat framework

Semua lewat GitHub + API-nya, 1 rps. Tujuan: daftar pendek 3–5 kandidat, bukan 50.

## Cari
1. `site:github.com "tool calling" agent framework python`
2. `site:github.com pydantic-ai vs smolagents`
3. `https://github.com/topics/ai-agent` (topic)
4. `https://github.com/topics/agent-framework`
5. `"openai compatible" "base_url" agent framework` (harus bisa diarahkan ke stub)

## Saring cepat (API, tanpa clone)
6. `curl -s https://api.github.com/repos/<owner>/<repo> | jq '{license:.license.spdx_id, stars:.stargazers_count, pushed:.pushed_at, archived}'`
7. Tolak `archived: true`; `pushed_at` > 6 bulan = risiko.
8. Tolak `license: null` bila kode akan diserap (catat NO-LICENSE bila tetap dipakai).
9. Hitung pkg di PyPI: `curl -s https://pypi.org/pypi/<pkg>/json | jq '.info.requires_dist|length'` (>60 = berat).
10. Cari dukungan `base_url` di README: `curl -s https://raw.githubusercontent.com/<o>/<r>/HEAD/README.md | grep -i base_url`

## Konfirmasi sebelum skor
11. `pip download <pkg> --no-deps -d /tmp/x` lalu lihat ukuran wheel.
12. Cek rilis terakhir PyPI (`info.version`, `upload_time`) — proyek mati tidak dipakai.
13. Cek isu terbuka soal tool-call: `https://github.com/<o>/<r>/issues?q=is%3Aissue+tool+call`.
14. Pastikan paket punya ekstra `[openai]` (atau sejenis) supaya bisa diuji tanpa vendor SDK.
15. Tulis 3 kandidat + alasan tolak kandidat lain SEBELUM menjalankan harness (hindari bias hasil).
