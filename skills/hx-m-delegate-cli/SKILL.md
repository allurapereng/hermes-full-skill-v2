---
name: hx-m-delegate-cli
description: 'Use when delegasi kode ke CLI agen: codex, agy, pi, oz.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: software-development
tags: [delegation, cli, codex, opencode, aider, headless]
triggers: [delegasi kode ke CLI agen, brief mandiri, jalankan agen headless, bandingkan codex opencode aider]
dependencies: [node, git, timeout, opencode, codex]
supersedes: [codex-delegate, codex-delegate-codex-delegate, antigravity-delegate, opencode-delegate, qoder-delegate, pi-delegate, warp-delegate, zcode-delegate, vibe-delegate, omp-delegate]
metadata:
  hermes:
    category: software-development
    tags: [delegation, cli, codex, opencode, aider, headless]
    related_skills: [hx-eval-framework-agent, subagent-driven-development]
  hermes_meta:
    kind: router
---

# Delegasi tugas kode ke CLI agen (satu pintu, sembilan tool)

Delegasi berguna saat tugas panjang/berulang dan repo sudah jelas. Yang wajib sama di semua tool: brief
mandiri, batas waktu, hasil di-review, commit oleh pengorkestrasi — **bukan** oleh agen CLI.

## When to use

- Tugas implementasi panjang/berulang yang lebih baik dikerjakan agen CLI lain, bukan di konteks utama.
- Butuh diff yang bisa direview dari satu brief mandiri.
- Perlu mode baca-saja untuk diagnosis cepat sebelum menyentuh berkas.
- Perlu menjalankan relay + berkas brief, atau menjalankan agen dengan model eksplisit.

Bukan untuk: satu perintah tunggal (cukup terminal), atau tugas yang butuh keputusan bertahap dengan manusia.

## Pilih jalur

| Tool | Biner | Pilih saat | Catatan |
|---|---|---|---|
| opencode | `opencode` | default; butuh `plan` (baca-saja) atau `build` | relay siap di `scripts/relay.mjs` (khusus opencode) |
| codex | `codex` | tugas implementasi besar, butuh penalaran model kuat | perintah langsung di alternatif |
| agy | `agy` | plugin/konteks Antigravity | lihat `references/alternatif.md#agy` |
| qoder | `qodercli` | alternatif murah; cek `--list-models` dulu | `references/alternatif.md#qoder` |
| pi | `pi` | tugas berulang cepat | `references/alternatif.md#pi` |
| warp | `oz` | lingkungan Warp | `references/alternatif.md#warp` |
| zcode | `zcode` | butuh config `zcode/cli` | `references/alternatif.md#zcode` |
| vibe | `vibe` | model Mistral | `references/alternatif.md#vibe` |
| omp | `omp` | Oh My Pi, tugas kode berulang | `references/alternatif.md#omp` |

Kalau ragu: **opencode mode plan** (tidak mengubah berkas), lalu build setelah brief disetujui.

## Prasyarat

- `node --version` (≥20) untuk relay; biner tool ada di PATH (`command -v <biner>`).
- Repo bersih: `git status --short` kosong atau sudah di-commit, supaya diff agen bisa dibaca.
- Brief ditulis ke berkas (bukan argumen) — batas jelas: tujuan, berkas yang boleh disentuh, larangan, kriteria selesai.

## Prosedur

1. Cek tool dan repo sebelum berangkat:
```bash
command -v opencode && node --version && git -C "$REPO" status --short | head
```
2. Tulis brief mandiri (10–25 baris): konteks, satu tujuan, berkas, larangan (jangan commit, jangan ubah tes), kriteria selesai yang bisa dicek.
```bash
cat > /tmp/brief.txt <<'TXT'
Tujuan: <satu kalimat>
Berkas boleh: <path>
Larangan: jangan commit; jangan sentuh tes; jangan ubah dependency
Selesai bila: <perintah cek> keluar 0
TXT
wc -l < /tmp/brief.txt
```
3. Jalankan relay dengan model eksplisit (bukan default), batas waktu keras:
```bash
timeout 900 node scripts/relay.mjs --brief /tmp/brief.txt --model opencode/big-pickle --cd "$REPO"
```
4. Untuk tugas berisiko/eksploratif: mode baca-saja dulu (`--agent plan`), baru build:
```bash
timeout 600 node scripts/relay.mjs --brief /tmp/brief.txt --agent plan --cd "$REPO"
```
5. Review hasil sendiri — diff, tes, dan berkas yang tak diminta berubah:
```bash
git -C "$REPO" diff --stat; git -C "$REPO" status --short
```
6. Catat ke ledger: tool, model, durasi, hasil (terima/tolak), alasan.
```bash
printf '%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" opencode "$MODEL" diterima >> ~/.hermes/staging/delegate.log
```

## Kriteria selesai

- Relay keluar 0 dan `result.json` ada (isi: model, durasi, exit, ringkasan).
- `git diff --stat` hanya menyentuh berkas yang disebut di brief.
- Perintah cek di brief keluar 0 saat dijalankan sendiri oleh pengorkestrasi.
- Ledger bertambah satu baris; commit dilakukan pengorkestrasi setelah review.

## Jebakan

- Brief di argumen `-p` terpotong shell; selalu berkas.
- `codex exec` memisah progres (stderr) dari jawaban akhir (stdout); `opencode run "..."` bentuk non-interaktifnya — jangan mengandalkan TUI di headless.
- Mode build tanpa `--auto` menggantung menunggu izin di headless.
- Tool tanpa model eksplisit memakai default vendor yang bisa berubah — patok selalu.
- Lebih dari satu agen pada worktree sama = konflik; pakai `git worktree` terpisah.
- Agen CLI boleh meninggalkan berkas sementara; periksa `git status`, jangan `git add -A` buta.

## Verifikasi

- Jalankan relay yang sama dua kali pada brief kosong; keduanya harus keluar 0 dan menghasilkan `result.json`.
- Uji kasus salah: `--model` dikosongkan → relay harus menolak (bukan memakai default diam-diam).
- Cocokkan jumlah baris ledger sebelum/sesudah.
- Simpan 3 baris bukti (perintah, exit, cuplikan result.json) di laporan.

## Rujukan

- `references/alternatif.md` — perintah langsung per tool (agy/qoder/pi/warp/zcode/vibe/omp).
- `scripts/relay.mjs` — relay headless (dari opencode-delegate; `--bin` untuk tool lain).
- `provenance.md` — 10 sumber yang digabung + manifest arsip.

## Sumber diperiksa

- `https://developers.openai.com/codex/non-interactive-mode` — `codex exec "<prompt>"` menjalankan Codex non-interaktif; progres ke stderr, hanya pesan akhir ke stdout; `--ephemeral` tidak menyimpan rollout; stdin yang dipipa jadi konteks tambahan (dibuka 2026-12-21).
- `https://aider.chat/docs/scripting.html` — `--message/-m` memproses satu instruksi lalu keluar; `--message-file`, `--yes`, `--dry-run`, `--no-auto-commits` tersedia untuk skrip (dibuka 2026-12-21).
- `https://opencode.ai/docs/en/cli` — `opencode run "..."` adalah bentuk programatif (default tanpa argumen membuka TUI); flag `--model provider/model` dan `--agent` (dibuka 2026-12-21).
