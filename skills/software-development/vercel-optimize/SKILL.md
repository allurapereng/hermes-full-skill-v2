---
name: vercel-optimize
description: 'Use when auditing deployed Vercel apps for cost and speed.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Vercel optimize

## When to use

- Audit deployed Vercel apps for cost and performance issues using metrics,
  project config, code scans, and version-aware recommendations.
- User complains about a Vercel bill, slow routes, cold starts, or asks
  "kenapa mahal / kenapa lambat" on a linked project.
- Before changing framework, rendering mode, or cache headers, and the team
  wants evidence from production signals first.
- Bukan untuk: aplikasi yang tidak di-deploy di Vercel, atau review kode
  umum tanpa metrik produksi (pakai `code-review-and-quality`); bukan untuk
  mengganti Observability Plus/CLI — skill ini memakai keduanya.

## Alur

- Prerequisites: CLI v53+ dengan `vercel metrics`, `vercel usage`,
  `vercel contract`, `vercel api`; sesi `vercel login`; Node.js 20+;
  Observability Plus untuk rekomendasi berbasis metrik route.
- 1. Collect, scan, and merge signals
- 1.1 Stop on blockers
- 2. Gate candidates (deterministic, `scripts/gate-investigations.mjs`)
- 2.1 Ask about audit scope when needed
- 2.2 Deep-dive and reconcile
- Print `exactChatMessage.body` exactly as returned. Do not summarize,
  truncate, reorder, or rewrite it.
- Then ask `questionText` using `questionPayload` when the host supports
  structured questions.
- If the user chooses a different number, rerun the gate with
  `--max-candidates <choice>`.

## Aturan kerja

- Metrics first. Recommendations start from Vercel production signals, not repo-wide grep.
- Deterministic gates. `scripts/gate-investigations.mjs` decides what deserves investigation.
- Candidate-bound scope. Read only files named by a candidate or a route-local import chain.
- Version-aware citations. Use only `references/docs-library.json`; invalid or version-mismatched citations are stripped.
- Customer copy. Read [references/voice.md](references/voice.md) before writing report text or chat output.
- Use cost magnitude phrases only; never customer-facing `$N` savings.

## Perintah kunci

```bash
RUN_DIR="$(mktemp -d -t vercel-optimize-XXXXXX)"
node scripts/collect-signals.mjs [projectId] > "$RUN_DIR/vercel-signals.json" 2> "$RUN_DIR/collect.stderr"
node -e 'JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"))' "$RUN_DIR/vercel-signals.json"

node scripts/scan-codebase.mjs <repo-root> > "$RUN_DIR/codebase.json"
node scripts/merge-signals.mjs "$RUN_DIR/vercel-signals.json" "$RUN_DIR/codebase.json" --out "$RUN_DIR/signals.json"

node scripts/gate-investigations.mjs "$RUN_DIR/signals.json" > "$RUN_DIR/gate.json"
node scripts/gate-investigations.mjs "$RUN_DIR/signals.json" --max-candidates 12 > "$RUN_DIR/gate.json"
node scripts/budget-summary.mjs "$RUN_DIR/gate.json" --format json > "$RUN_DIR/budget-summary.json"
node scripts/deep-dive.mjs "$RUN_DIR/signals.json" "$RUN_DIR/gate.json" --cwd <project-dir> > "$RUN_DIR/investigation-evidence.json"
```

Scope yang benar: `collect-signals.mjs` me-resolve `commandScope.cliScope` dan memverifikasi
akun bisa membaca project sebelum cek Observability Plus. Jangan jalankan `vercel usage`,
`vercel metrics`, atau `vercel contract` manual tanpa `--scope` yang sama.

## Gerbang blocker (jangan diam-diam jatuh ke mode kode saja)

| Blocker | Aksi |
|---|---|
| `unsupported_framework` | tampilkan prompt unsupported-framework di `references/asli.md` |
| `no_traffic` | sebut metrik route tipis; lanjut hanya bila user setuju |
| `payment_required` / `no_oplus_probe` | render `references/observability-plus.md` verbatim lalu tanya |
| `project_disabled` | minta user mengaktifkan Observability Plus atau terima audit terbatas |
| `daily_quota_exceeded` | berhenti; kuota habis, ulang setelah UTC midnight atau tanya terbatas |
| `not_linked` | `vercel link --yes --project <project-name-or-id> --cwd <app-dir>` lalu ulang Step 1 |
| `PROJECT_SCOPE_UNRESOLVED` / `PROJECT_SCOPE_MISMATCH` | berhenti, tanya project+team scope; jangan menebak dari `vercel whoami` |

Jika user menerima audit terbatas, ulangi collection dengan:

```bash
node scripts/collect-signals.mjs [projectId] --continue-without-observability > "$RUN_DIR/vercel-signals.json" 2> "$RUN_DIR/collect.stderr"
```

## Jebakan

- Jangan mencampur scope: usage tanpa scope bisa melaporkan organisasi pribadi
  sementara metrik route dari project tim.
- `vercel` CLI tidak terpasang di VPS ini (terukur `which vercel` → kosong);
  jalur nyata lewat `node scripts/*.mjs`, bukan memanggil `vercel` langsung.
- Skrip menerima path posisional, **bukan** `--help`; `node scripts/gate-investigations.mjs --help`
  gagal dengan `ENOENT ... '--help'` (terukur).
- Output gate memuat `toLaunch`, `platform`, `gated`, `budget`; kandidat `gated`
  tetap wajib muncul di laporan.
- Jangan mengutip angka dolar ke pelanggan; pakai frasa magnitudo biaya.

## Verifikasi

- Jalankan `node scripts/budget-summary.mjs "$RUN_DIR/gate.json" --format json` pada satu contoh,
  cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil deterministik harus sama (kecuali `appliedAt`).
- Jalankan `node scripts/gate-investigations.mjs --help` sebagai uji negatif: harus gagal
  dengan ENOENT, menandakan skrip butuh path posisional.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://vercel.com/docs/cli/metrics
- https://vercel.com/docs/cli/usage
- https://vercel.com/docs/observability/observability-plus
- https://vercel.com/docs/cli/inspect

## Rujukan

- references/asli.md
- references/candidates.md
- references/data-collection.md
- references/docs-library.json
- references/doctrine.md
- references/observability-plus.md
- references/playbooks
- references/recommendations.md
- scripts/budget-summary.mjs
- scripts/build-docs.mjs
- scripts/check-citations.mjs
- scripts/check-docs-fresh.mjs
- scripts/collect-signals.mjs
- scripts/collect-sub-agent-outputs.mjs
- scripts/deep-dive.mjs
- scripts/gate-investigations.mjs
