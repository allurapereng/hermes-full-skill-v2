---
name: canvas
description: 'Use when listing Canvas LMS courses and assignments.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [canvas, lms, api, read-only, python]
triggers:
  - "daftar course Canvas / tugas kuliah"
  - "CANVAS_API_TOKEN, canvas_api.py"
  - "list_assignments urut due_at"
dependencies:
  - Python 3 (stdlib) + scripts/canvas_api.py
  - CANVAS_API_TOKEN dan CANVAS_BASE_URL di ${HERMES_HOME}/.env
metadata:
  hermes:
    category: productivity
---

# Canvas LMS: kursus & tugas (read-only)

Akses baca ke Canvas LMS: daftar course dan assignment lewat REST API dengan token
pribadi. `scripts/canvas_api.py` menangani paginasi `Link` header otomatis. Skill ini
tidak pernah menulis ke Canvas.

## When to use

- User bertanya course/tugas apa yang aktif, atau kapan deadline sebuah assignment.
- Perlu inventaris course dengan kode dan workflow_state.
- Perlu assignment satu course diurutkan berdasarkan `due_at`.

Bukan untuk: submit assignment, kirim nilai, atau mengubah course -> read-only, tidak didukung; sumber tugas non-Canvas (Moodle/Blackboard) -> API berbeda; LMS scraping lewat browser.

## Langkah kerja

1. Siapkan token: Canvas -> Account -> Settings -> **Approved Integrations** -> **+ New Access Token**. Simpan di `${HERMES_HOME}/.env`:
   `CANVAS_API_TOKEN=...` dan `CANVAS_BASE_URL=https://sekolah.instructure.com` (tanpa slash akhir).
2. Verifikasi auth: `python $HERMES_HOME/skills/productivity/canvas/scripts/canvas_api.py list_courses --enrollment-state active`.
3. Ambil assignment: `... list_assignments <course_id> --order-by due_at`.
4. Untuk data mentah/field lengkap, pakai curl dengan header `Authorization: Bearer $CANVAS_API_TOKEN`
   dan `per_page=` + `order_by=`.
5. Verifikasi hasil: jumlah item masuk akal, `html_url` bisa dibuka, `due_at` sesuai timezone
   (API mengembalikan UTC, `Z`).

## Contoh

```bash
CANVAS="python $HERMES_HOME/skills/productivity/canvas/scripts/canvas_api.py"
$CANVAS list_courses --enrollment-state active
$CANVAS list_assignments 12345 --order-by due_at

curl -s -H "Authorization: Bearer $CANVAS_API_TOKEN" \
  "$CANVAS_BASE_URL/api/v1/courses/12345/assignments?per_page=50&order_by=due_at"
```

## Edge case

- **401**: token kedaluwarsa/dicabut -> buat token baru di Settings.
- **403**: token ada tetapi tak punya akses ke course itu.
- **Daftar course kosong**: coba tanpa `--enrollment-state`, atau cek `CANVAS_BASE_URL` (host sekolah lain).
- **429**: Canvas memakai *dynamic throttling* (biaya per request, kuota pulih bertahap). Respons menyertakan `X-Request-Cost` dan `X-Rate-Limit-Remaining`; tunggu lalu retry. Request paralel kena penalti pre-flight, jadi jalankan satu per satu.
- **Paginasi**: ikuti header `Link` (`rel="next"`); script sudah melakukannya. Jangan menaikkan `per_page` berlebihan.
- **`due_at` null**: assignment tanpa deadline (atau belum dipublikasikan) — jangan diperlakukan sebagai error.
- **Deskripsi terpotong** (500 char di output script): ambil `html_url` untuk teks penuh.

## Guardrail

- **Read-only**: jangan pernah POST/PUT/DELETE ke Canvas dari skill ini.
- Jangan menulis token ke berkas proyek, log, atau output percakapan; hanya di `.env`/env var.
- Jangan menebak ID course; cari lewat `list_courses` dulu.
- Jangan menyerahkan daftar tugas tanpa menyebut tanggal acuan (UTC vs lokal user).
- Hormati throttling: jangan retry loop tanpa jeda; satu request bersamaan.

## Kriteria selesai

- Token terverifikasi (satu panggilan sukses) atau kegagalan dilaporkan apa adanya.
- Daftar course/assignment yang diminta diambil lengkap (paginasi selesai, bukan halaman pertama saja).
- Deadline dilaporkan dengan timezone yang jelas; `html_url` disertakan untuk assignment.
- Bila 429/401/403: pesan asli + langkah perbaikan disampaikan ke user.

## Sumber

- https://canvas.instructure.com/doc/api/file.throttling.html (dibuka 2026-12-21; redirect ke developerdocs.instructure.com) — dynamic throttling, `429`, header `X-Request-Cost` dan `X-Rate-Limit-Remaining`, penalti request paralel, kuota per token.
- https://community.instructure.com/en/instructure/discussion/51450/handling-pagination (dibuka 2026-12-21) — praktik paginasi API Canvas berbasis header `Link`.
- https://raw.githubusercontent.com/NousResearch/hermes-agent/main/optional-skills/productivity/canvas/SKILL.md (terlihat di hasil pencarian, 2026-12-21).
