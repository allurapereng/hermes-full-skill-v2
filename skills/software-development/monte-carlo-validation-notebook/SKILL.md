---
name: monte-carlo-validation-notebook
description: Use when generate a SQL Notebook with validation queries.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [monte-carlo, dbt, sql-notebook, validation, data-quality]
triggers:
  - "validate dbt model or snapshot changes with Monte Carlo SQL Notebook queries"
  - "generate an import URL / notebook YAML from a GitHub PR or local dbt repo"
  - "compare prod_db vs dev_db row counts, nulls, or freshness before merge"
dependencies: [python3, pyyaml, gh]
metadata:
  hermes:
    category: software-development
    tags: [dbt, data-quality, monte-carlo]
    related_skills: [supabase, postgres-readonly-queries]
---

# Monte carlo validation notebook

Generate a SQL Notebook with validation queries for dbt changes, lalu buka di
interface MC Bridge lewat import URL base64.

## When to use

- User wants to **validate dbt model or snapshot changes** with Monte Carlo SQL Notebook queries.
- Target berupa **GitHub PR URL** (PR mode) atau **local dbt repo path** (local mode).
- Butuh **comparison query prod vs dev** (row count, null rate, distinct key, timestamp bounds) sebelum merge.
- Menyusun notebook YAML lalu encode ke `<MC_BASE_URL>/notebooks/import#<base64>` untuk direview.

Bukan untuk: query ad-hoc ke warehouse produksi (pakai koneksi read-only sendiri); menjalankan notebook otomatis di CI; menggantikan `dbt test` atau unit test dbt.

## Alur

1. **Parse argumen**: `Target` (wajib: PR URL atau path repo), `--mc-base-url` (default `https://getmontecarlo.com`), `--models m1,m2` (nama tanpa `.sql`, maks 10 model berubah).
2. **Deteksi mode**: mengandung `://` atau `github.com` → PR mode; path (`.`, `/path`, relatif) → local mode.
3. **PR mode**: `gh auth status` harus hijau; ambil file berubah via `gh pr view --json files`, ambil metadata base/head compiled relation (jangan percaya konvensi `PROD` hardcoded di helper).
4. **Resolve schema** per model: `python3 scripts/resolve_dbt_schema.py dbt_project.yml models/...sql` (routing `dbt_project.yml` + override config model; prefix `PROD_` kecuali `--no-prefix`).
5. **Susun YAML**: parameter `text` `prod_db` dan `dev_db`, sel `sql` tunggal (`{{prod_db}}.<SCHEMA>.<TABLE>`) dan comparison (`{{prod_db}}` vs `{{dev_db}}`), plus `markdown` untuk hipotesis.
6. **Encode**: `python3 scripts/generate_notebook_url.py notebook.yml` → URL base64; `--open` hanya setelah isi direview.
7. **Serahkan ke user** untuk dijalankan di MC Bridge; skill ini tidak mengeksekusi query.

```yaml
version: 1
metadata:
  id: orders-validation-7f3k2   # kebab-case + sufiks acak
  name: Orders validation
  created_at: "2026-01-01T00:00:00Z"
  updated_at: "2026-01-01T00:00:00Z"
default_context:
  database: ANALYTICS
  schema: PROD
cells:
  - id: p1
    type: parameter
    content: '{"config":{"type":"text","default":"ANALYTICS_PROD"}}'
  - id: c1
    type: sql
    content: |
      select count(*) as n, count(distinct order_id) as keys
      from {{prod_db}}.PROD.FCT_ORDERS
    display_type: table
```

## Perintah kunci

```bash
python3 -m pip install pyyaml
gh auth status

# PR mode: model yang berubah
gh pr view https://github.com/owner/repo/pull/123 --json files \
  | python3 -c "import sys,json;print([f['path'] for f in json.load(sys.stdin)['files']])"

# schema output model
python3 scripts/resolve_dbt_schema.py dbt_project.yml models/marts/fct_orders.sql
python3 scripts/resolve_dbt_schema.py dbt_project.yml models/marts/fct_orders.sql --default PROD --no-prefix

# encode YAML -> import URL (cetak saja; --open hanya setelah review)
python3 scripts/generate_notebook_url.py notebook.yml --mc-base-url https://getmontecarlo.com
```

```
<MC_BASE_URL>/notebooks/import#<base64-encoded-yaml>
```

## Jebakan

- **Import URL = isi notebook dalam base64 yang bisa di-decode** — jangan taruh kredensial atau nama tabel sensitif. Review sebelum `--open`.
- **`--mc-base-url` wajib HTTPS**, tanpa userinfo/query/fragment; validator script menolak selain itu.
- **Konvensi `PROD` hardcoded di helper** bukan kebenaran di PR mode: pakai metadata base/head compiled relation.
- **Dialect SQL beda** (identifier quoting, `count(distinct a,b)`, timestamp/interval) — template perlu review warehouse.
- **`LIMIT` tidak membatasi scan cost** — pakai read-only credential, timeout, scan budget; jangan jalankan query saat generate.
- **`--models` tanpa `.sql`**; kalau lebih dari 10 model berubah, default memotong di 10.
- **`gh` belum login** → PR mode gagal sebelum ada output.
- **`id` duplikat / tanpa sufiks** → import gagal; pakai kebab-case + sufiks acak.
- **YAML tanpa `version`** → `generate_notebook_url.py` menolak (exit 1) — itu perilaku benar.

## Rujukan

- references/asli.md — command + spec YAML + limitations
- references/detailed-guide.md — prosedur lengkap (22 KB)
- scripts/resolve_dbt_schema.py — schema resolver
- scripts/generate_notebook_url.py — encoder + validator YAML

## Guardrail

- Read-only terhadap repo: hanya baca `dbt_project.yml`/model, tulis YAML di direktori kerja.
- Jangan mengeksekusi SQL ke warehouse dari skill ini; user menjalankannya di MC Bridge.
- Jangan menaruh secret/nama tabel sensitif di YAML yang di-encode.
- Hanya target yang diberikan user; jangan memasang watcher atau auto-import.

## Kriteria selesai

- [ ] Mode (PR/local) terdeteksi; `gh auth status` (PR mode) dilaporkan.
- [ ] Schema tiap model hasil `resolve_dbt_schema.py`, bukan asumsi `PROD`.
- [ ] Notebook punya parameter `prod_db`/`dev_db` dan minimal satu comparison query.
- [ ] `generate_notebook_url.py` exit 0 dan URL tercetak (tanpa `--open`).
- [ ] Batas dialect/scan cost disebut ke user.

## Verifikasi

- Jalankan `scripts/generate_notebook_url.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah (YAML tanpa `version`) — harus beda status.

## Sumber

- https://docs.getmontecarlo.com/docs/sql-notebooks
- https://github.com/monte-carlo-data/mc-agent-toolkit/blob/HEAD/skills/generate-validation-notebook/SKILL.md
- https://docs.getmontecarlo.com/docs/dbt-core
