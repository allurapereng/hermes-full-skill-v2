# Provenance

## Asal

38 skill di `/root/.hermes/skills/venice/*` (29) dan `/root/.hermes/skills/venice-agent/*` (9), vendor `impor`, author `kurasi-hermes`, lisensi **MIT** (diwarisi; tidak ada berkas lisensi terpisah, lisensi dibaca dari frontmatter tiap sumber).

Semua skill adalah hasil impor dokumentasi `docs.venice.ai` / spesifikasi OpenAPI `https://api.venice.ai/api/v1/swagger.yaml`. Bukti hidup: lihat `verification.md` (panggilan nyata 2026-12-19).

## Diubah apa

- 29 SKILL.md + 101 berkas `references/` + 2 skrip/snapshot dikondensasi menjadi 1 SKILL.md (8,2 KB) + 13 reference tematik.
- Duplikasi antar skill (tiap skill mengulang bentuk error, aturan auth, dan tabel field yang sama) disatukan: error → `references/errors.md`, auth/x402 → `references/x402-and-auth.md`.
- Per-endpoint dipetakan ke tabel endpoint di SKILL.md; detail per grup ke reference (bukan satu skill per endpoint).
- Tidak ada fakta yang diubah; harga/model tetap snapshot dan diperintahkan dicek hidup via `/models`.
- Tautan antar-skill (`../venice-x/SKILL.md`) diganti rujukan relatif (`references/...`).

## Hash

SHA256 seluruh pohon sumber dan per-berkas ada di `/root/.hermes/skills-arsip/merge-20261219-231935/MANIFEST.json`.

Total bytes sumber (md): 454.563 B. Hasil: lihat `rasio.txt` (target ≤55%).
