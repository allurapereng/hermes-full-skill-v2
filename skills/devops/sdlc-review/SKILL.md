---
name: sdlc-review
description: 'Use when reviewing Kanban handoffs before completion.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [devops, review, kanban, sdlc, quality-gate]
triggers:
  - review lane
  - review_requested handoff
  - kanban_request_changes
  - independent verdict
dependencies:
  - kanban tools
metadata:
  hermes:
    category: devops
---

# SDLC review — verdict atas handoff Kanban

Memverifikasi pekerjaan yang masuk ke lane `review` dari run implementasi, lalu
memilih tepat satu dari tiga verdict: **approve**, **request changes**, atau **escalate**.
Skill ini menilai deliverable dan buktinya; tidak mengambil alih pekerjaan implementer.

## When to use

- Dispatcher memanggilmu untuk task yang di-claim dari lane `review`.
- Implementer mengirim handoff `review_requested` dan task butuh verdict independen.
- Re-review setelah perubahan diminta: perlu memastikan koreksi benar dan tidak ada regresi.
- Acceptance criteria harus dipetakan ke bukti nyata sebelum task ditutup.

Bukan untuk: review card hilir yang terpisah (itu pekerjaan implementasi biasa dengan spec
sendiri), menulis ulang kode implementer, atau menyetujui tanpa membaca deliverable.

## Langkah kerja

1. `kanban_show` dulu — baca spec, acceptance criteria, handoff terakhir, dan riwayat run.
2. Pecah acceptance criteria menjadi checklist; tandai mana yang butuh eksekusi nyata.
3. Periksa deliverable: `read_file`/`search_files`, lalu jalankan pemeriksaan yang relevan
   (`pytest`, `python -m compileall`, `npm test`, skrip verifikasi milik task).
4. Jika perlu, jalankan satu kasus negatif untuk memastikan tes benar-benar menangkap kesalahan.
5. Pilih satu verdict:
   | Verdict | Kondisi | Aksi terminal |
   |---|---|---|
   | Approve | Semua AC terpenuhi + bukti ada | `kanban_complete` |
   | Request changes | Cacat implementasi yang bisa diperbaiki | `kanban_comment` lalu `kanban_request_changes` |
   | Escalate | Butuh keputusan manusia / prasyarat eksternal | `kanban_block` |
6. Tulis ringkasan verdict dengan bukti konkret (perintah, hasil, file:baris); tanpa rahasia.
7. Jangan mengedit file implementasi. Jika menemukan cacat, kembalikan lewat request changes.

Contoh ringkasan verdict (`kanban_comment`):

```text
Verdict: request changes
AC1 (endpoint 404 untuk id tak ada) — GAGAL: `curl -s -o /dev/null -w '%{http_code}' /api/x/999` → 200
  Bukti: handler mengembalikan None tanpa cek; tests/test_api.py::test_missing tidak ada.
AC2 (pytest lulus) — LULUS: 14 passed.
AC3 (docs) — belum dicek karena AC1 harus diperbaiki dulu.
Perbaikan yang diminta: tambah cek 404 + test untuk id tak ada, lalu request review lagi.
```

## Edge case

- **Handoff tidak menyebut file yang diubah** → cari via `git status`/`search_files`; jangan percaya
  ringkasan sebagai bukti.
- **Task tidak bisa diuji di lingkungan ini** (butuh GPU/DB eksternal) → catat alasan eksplisit
  dan bukti statis yang ada; pilih `kanban_request_changes` bila AC tidak bisa diverifikasi,
  atau `kanban_block` bila butuh sumber daya eksternal.
- **Re-review tanpa daftar perubahan** → baca komentar review sebelumnya dan bandingkan diff;
  jangan setujui berdasarkan "sudah diperbaiki".
- **Reviewer lain sudah memberi verdict** → baca riwayat; jangan menimpa verdict tanpa alasan.
- **Cacat gaya vs perilaku**: nits gaya bukan alasan request changes bila standar repo terpenuhi.
- **Prior run mengubah scope** → cek apakah AC masih sama; perubahan scope harus lewat spec.

## Guardrail

- Jangan menandai `kanban_complete` tanpa memetakan setiap AC ke bukti.
- Jangan mengedit deliverable; itu menghapus batas kepemilikan dan merusak re-review.
- Jangan pakai `kanban_block` untuk rework biasa — itu untuk blocker eksternal/keputusan manusia.
- Jangan menempelkan secret, token, atau isi `.env` ke komentar review.
- Jangan menyetujui hanya karena handoff bilang "tests pass" — jalankan atau baca output tesnya.

## Kriteria selesai

- [ ] `kanban_show` dibaca untuk task dan run saat ini.
- [ ] Setiap AC dipetakan ke bukti (perintah + hasil, atau alasan eksplisit).
- [ ] Deliverable nyata diperiksa; perubahan sebelumnya diuji ulang pada re-review.
- [ ] Tepat satu aksi terminal dipanggil.
- [ ] Ringkasan berisi bukti konkret, tanpa secret.
- [ ] Tidak ada file implementasi yang diedit reviewer.

## Sumber

- https://sprintflint.com/templates/pr-review-checklist?locale=en
- https://github.com/jmagly/aiwg/blob/main/agentic/code/frameworks/sdlc-complete/flows/handoff-checklist-template.md
- https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/about-pull-request-reviews

Tabel verdict mengikuti tiga keputusan review GitHub (Comment / Approve / Request changes);
`kanban_block` memetakan ke eskalasi, bukan keputusan review biasa.

Referensi lokal: `references/procedure.md`, `references/review-lenses.md`.
