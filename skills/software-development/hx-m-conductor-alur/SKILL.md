---
name: hx-m-conductor-alur
description: "Use when running Conductor track workflow in a repo."
vendor: skillforge
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - conductor
  - track
  - tdd
  - workflow
triggers:
  - repo punya folder conductor/ dan tugas masuk sebagai track
  - bikin track baru, implement task, revert unit, atau audit conductor/
  - perlu ikuti workflow.md untuk TDD dan strategi commit
dependencies:
  - git
  - conductor/ directory
metadata:
  hermes:
    category: software-development
  hermes_meta:
    kind: router
supersedes: [conductor-new-track, conductor-implement, conductor-revert, conductor-validator]
---

# Alur track Conductor — buat, kerjakan, batalkan, periksa

Conductor menyimpan rencana di pohon `conductor/` dalam repo: satu berkas per track, penanda
status, aturan TDD/commit di `workflow.md`. Router ini memegang keempat fase sebagai satu siklus.

## When to use

- Repo punya `conductor/` (atau mau dibuat) dan tugas masuk sebagai **track**.
- Membuat track baru (feature/bug/chore/refactor) dengan spec + plan.
- Mengeksekusi task track yang ada mengikuti TDD/commit dari `workflow.md`.
- Membatalkan pekerjaan per unit logis (task/fase/track) dengan riwayat git utuh.
- Mengaudit konsistensi `conductor/`: berkas hilang, tautan rusak, `[x]` tanpa bukti.

Bukan untuk: repo tanpa `conductor/` dan tanpa niat memakainya (pakai skill `plan`), atau branch
Conductor Cloud (pakai UI `npx conductor`).

## Peta fase

| Fase | Masuk dari | Keluaran |
|---|---|---|
| `new-track` | ide/isu baru | `tracks/<id>/spec.md` + `plan.md`, baris `[ ]` |
| `implement` | track `[ ]`/`[~]` | task `[x]` + commit per task, tes lulus |
| `revert` | arah kerja salah | commit revert per unit, penanda `[ ]` |
| `validator` | sebelum serah terima | temuan baca-saja |

## Prasyarat

- Wajib ada: `conductor/index.md`, `conductor/product.md`, `conductor/tech-stack.md`,
  `conductor/workflow.md`, `conductor/tracks.md`. Hilang → jalankan `/conductor:setup`, jangan mengarang.
- Repo bersih atau sudah di-commit sebelum `revert`.
- `workflow.md` dibaca dulu: tingkat TDD, strategi commit, checkpoint ditentukan di sana.

## Alur kerja

Bentuk tetap: `tracks.md` berisi `- [ ] <id> — <judul>` (`[~]` jalan, `[x]` selesai);
`tracks/<id>/spec.md` (masalah, aktor, kriteria terima); `tracks/<id>/plan.md` (fase → task,
satu perilaku per task).

1. **new-track** — cek konteks, lalu tanya **satu** pertanyaan per giliran: jenis → deskripsi
   1–2 kalimat → "As a …, I want …, so that …" → dependensi → konfirmasi. Baru tulis spec+plan
   dan daftarkan `[ ]`. Tanpa kode di fase ini.
```bash
test -f conductor/tracks.md && grep -c '^\- \[' conductor/tracks.md
```
2. **implement** — pilih track, baca `workflow.md`, kerjakan **satu task** per putaran:
   tes gagal → kode minimal → tes lulus → centang `[x]` → commit dengan id track di subjek.
   Berhenti di checkpoint `workflow.md`.
```bash
grep -n '^\- \[[ ~]\]' conductor/tracks.md   # track terbuka
git log --oneline -3                          # batas aman revert
```
3. **revert** — `git status --short` wajib kosong; kotor → tawarkan stash / commit dulu / batal.
   Tolak bila `.git/MERGE_HEAD` atau `.git/rebase-merge` ada. Batalkan per unit dengan `git revert`
   (riwayat utuh), commit dicari dari id track + task; lalu penanda kembali `[ ]` + alasan di `plan.md`.
```bash
git log --oneline --grep="<trackId>" --grep="Task <X.Y>" --all-match
git revert --no-edit <sha>        # satu unit per perintah, bukan sekaligus
```
4. **validator** — baca-saja dari root proyek; path hilang = temuan, bukan izin membuat:
```bash
ls -ld conductor/ conductor/tracks/
ls conductor/index.md conductor/product.md conductor/tech-stack.md conductor/workflow.md conductor/tracks.md
grep -n '\[x\]' conductor/tracks.md          # tiap [x] butuh commit + bukti tes
```
   Keluaran: `berkas | temuan | kontrak diharapkan | usul koreksi`. Perbaiki hanya bila diminta;
   jangan sentuh rencana ada atau perubahan belum di-commit.

## Jebakan

- **`[x]` bukan bukti.** Cocokkan dengan commit dan keluaran tes; tanpa keduanya = temuan.
- **`tracks/` ada ≠ track lengkap** — `spec.md`/`plan.md` bisa hilang; periksa per berkas.
- **Revert di pohon kotor** mencampur perubahan asing; bersihkan dulu.
- **Revert commit yang membuat track ikut menghapus `spec.md`/`plan.md`** (terbukti: `ls` gagal setelah
  revert) — kembalikan berkas track atau siapkan ulang dari `git show <sha> -- <path>`.
- **Commit tanpa id track** membuat `--grep` gagal; id wajib di subjek.
- **new-track menumpuk pertanyaan** menghilangkan konteks; satu pertanyaan, tunggu jawaban.

## Verifikasi

- Tiap fase: perintah di atas dijalankan, keluaran asli dikutip.
- `revert`: `git log --oneline -3` sebelum/sesudah memuat commit revert, `git status --short` kosong lagi.
- `validator`: satu kasus sah dan satu kasus sengaja rusak (hapus `plan.md`) memberi temuan berbeda.
- `implement`: tes task benar-benar merah → hijau pada commit itu.

## Guardrail

- Jangan mengarang berkas `conductor/` yang hilang; jalankan `/conductor:setup` atau laporkan.
- Jangan memperbaiki temuan validator tanpa diminta; validator baca-saja.
- Jangan `git revert` di pohon kotor atau saat merge/rebase berlangsung.
- Jangan menandai `[x]` tanpa commit + bukti tes.
- Jangan memakai skill ini pada repo tanpa niat memakai `conductor/`.

## Kriteria selesai

- [ ] Fase yang diminta selesai dengan perintah verifikasi dijalankan.
- [ ] `conductor/` konsisten: berkas wajib ada, tautan valid.
- [ ] Setiap `[x]` punya commit dan bukti tes.
- [ ] Revert: `git status --short` kosong dan commit revert terlihat.
- [ ] Validator menghasilkan tabel temuan yang bisa direproduksi.

## Sumber

- `https://www.conductor.build/docs/concepts/workflow` — konsep workflow Conductor (workspace, branch, review).
- `https://www.conductor.build/docs` — dokumentasi resmi Conductor.
- `https://github.com/conductor-oss` — org contoh untuk referensi alur berbasis track.

## Rujukan

- `parity.csv` — peta kapabilitas 4 sumber ke bagian router ini.
- `provenance.md` — sumber, arsip, manifest pemulihan.
- `verification.md` — hasil gerbang + bukti perintah nyata.
