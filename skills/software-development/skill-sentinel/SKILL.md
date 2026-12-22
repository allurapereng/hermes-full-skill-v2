---
name: skill-sentinel
description: 'Use when auditing the health of a skill ecosystem.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Skill sentinel

## When to Use

- Pengguna minta **audit ekosistem skill**: kesehatan, kualitas kode, keamanan, governance, dokumentasi, dependensi, atau cross-skill duplication.
- Pengguna menyebut "auditar skills", "qualidade skills", "verificar skills ecossistema", "saude ecossistema skills", "skills duplicadas", atau "otimizar skills".
- Butuh skor per skill + rekomendasi skill baru (gap analysis) dan tren dibanding audit sebelumnya.
- Ingin memeriksa satu skill saja (`--skill <nama>`) atau output JSON untuk diproses.
- Bukan untuk: menulis/mengedit skill (pakai `skill-creator`/`hx-penulis-skill-terukur`), lint frontmatter saja (pakai `skill_lint.py`), atau audit keamanan aplikasi biasa.

## Alur kerja

1. Set root ekosistem yang mau diaudit: `SKILL_SENTINEL_ROOT` (default: folder induk skill ini, jadi harus diset eksplisit untuk pustaka penuh).
2. Pastikan dependensi (`pyyaml>=6.0`) terpasang.
3. Scan dulu untuk melihat skill yang ditemukan: `python3 scripts/scanner.py`.
4. Jalankan audit penuh atau satu skill; untuk pipeline pakai `--format json`.
5. Baca ringkasan: skor per dimensi (bobot 0.20 code_quality, 0.20 security, 0.15 performance, 0.15 governance, 0.15 documentation, 0.15 dependencies) dan findings per severity.
6. Bandingkan dengan audit sebelumnya (`--compare`) atau lihat riwayat (`--history`); rekomendasi gap pakai `--recommend`.
7. Tindak lanjuti findings; state/DB disimpan di `SKILL_SENTINEL_STATE_DIR` (default `~/.local/state/skill-sentinel`), bukan di folder skill.

## Perintah nyata

```bash
# Dependensi (hanya pyyaml)
python3 -m pip install -r scripts/requirements.txt

# Arahkan ke pustaka skill yang sebenarnya
export SKILL_SENTINEL_ROOT=/root/.hermes/skills
export SKILL_SENTINEL_STATE_DIR=/root/.local/state/skill-sentinel

# Scan inventaris
python3 scripts/scanner.py

# Audit penuh / satu skill / rekomendasi / tren
python3 scripts/run_audit.py
python3 scripts/run_audit.py --skill instagram --format json
python3 scripts/run_audit.py --recommend
python3 scripts/run_audit.py --compare
python3 scripts/run_audit.py --history

# Audit hanya root tertentu (read-only)
python3 scripts/run_audit.py --root /root/.hermes/skills --format json

# Audit log + statistik DB
python3 scripts/governance.py
python3 scripts/db.py
```

## Ambang & bobot (dari `scripts/config.py`)

- Dimensi: code_quality 0.20, security 0.20, performance 0.15, governance 0.15, documentation 0.15, dependencies 0.15.
- Label: 90–100 Excelente · 75–89 Bom · 50–74 Adequado · 25–49 Precisa melhorar · 0–24 Critico.
- Ambang kode: kompleksitas sikomatik per fungsi 10, panjang fungsi 50 baris, panjang berkas 500 baris.
- Pola yang dicari: bare/broad except, secret hardcoded, SQL injection (f-string di query), cakupan docstring, dependensi.
- Scanner: kedalaman maks 3, mengabaikan `.git`, `node_modules`, `venv`, `__pycache__`, `data`, dan `skill-sentinel` (tidak mengaudit dirinya sendiri).

## Jebakan

- Default `SKILLS_ROOT` adalah **folder induk skill ini** (`software-development/`), bukan seluruh `~/.hermes/skills` — set `SKILL_SENTINEL_ROOT` atau `--root` kalau ingin pustaka penuh.
- State DB dan report masuk ke `~/.local/state/skill-sentinel` (atau `SKILL_SENTINEL_STATE_DIR`), bukan `data/` di folder skill; jangan mencari di folder skill.
- Skill ini sengaja tidak mengaudit dirinya sendiri (`IGNORE_DIRS` memuat `skill-sentinel`).
- Analyzer non-dokumentasibutuh `python_files`; skill tanpa kode Python hanya dinilai dimensi dokumentasi/governance.
- `--compare` butuh audit sebelumnya di DB; pada DB kosong tidak ada tren.
- Jangan menafsirkan skor tinggi sebagai jaminan keamanan; findings tetap harus dibaca per severity.

## Verifikasi

- `python3 scripts/run_audit.py --skill <nama> --format json` menghasilkan JSON valid dan exit 0; cek `scores` + `findings`.
- Jalankan 2× dengan root yang sama; skor dan jumlah findings harus stabil.
- `python3 scripts/db.py` menunjukkan audit run tercatat (status + score) setelah audit.
- Uji satu skill yang tidak ada: harus error jelas, bukan laporan kosong yang diklaim sukses.

## Rujukan

- references/analysis_criteria.md
- references/asli.md
- references/schema.md
- references/security_patterns.md
- references/skill_template.md
- scripts/analyzers
- scripts/config.py
- scripts/cost_optimizer.py
- scripts/db.py
- scripts/governance.py
- scripts/recommender.py
- scripts/report_generator.py
- scripts/requirements.txt

## Sumber

- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices — panduan penulisan skill (struktur, evaluasi, deskripsi).
- https://github.com/anthropics/skills — contoh skill resmi untuk dibandingkan strukturnya.
- https://agentskills.io/ — spesifikasi/ekosistem Agent Skills.
- https://docs.python.org/3/library/argparse.html — pola CLI `--skill/--format/--root` yang dipakai skrip.
