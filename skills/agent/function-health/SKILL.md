---
name: function-health
description: 'Use when reading Function Health lab results and notes.'
vendor: MuseAI-Skills
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [health, lab, biomarker, fhir, clinician, oauth]
triggers:
  - "ambil riwayat biomarker lab atau catatan konsultasi klinisi dari Function Health"
  - "meringkas tren biomarker dengan LOINC code lintas vendor"
  - "menyambungkan atau memutus Function Health lewat authorize-url"
  - "menangani hasil kosong / catatan terpotong tanpa mengarang nilai"
metadata:
  hermes:
    category: agent
---

# Function Health

## When to Use
Retrieve lab biomarker results and clinician notes from.

- Mengambil riwayat biomarker lab (observations) dan catatan klinisi (documents).
- Meringkas tren biomarker memakai LOINC code lintas periode.
- Menyambungkan akun Function Health lewat alur OAuth `authorize-url`.
- Bukan untuk: diagnosis atau saran medis pengganti dokter, data dari Withings/Apple Health/Google Health Connect (`withings`, `apple-healthkit`, `google-health-connect`), atau aplikasi lab lain.

## Alur kerja

1. **Cek status**: `function-health status`; bila belum `connected`, jalankan `authorize-url` dan kirim tautan markdown saja.
2. **Ambil data**: `function-health observations --count N` untuk biomarker, `function-health documents --count N` untuk catatan klinisi.
3. **Untuk tren/histori panjang**: `--all` (paginate penuh), lalu normalisasi dengan LOINC code.
4. **Ringkas**: nama biomarker, tanggal koleksi, nilai, rentang referensi, interpretasi (bila ada); catatan klinisi dari konten JSON terstruktur.
5. **Tandai keterbatasan**: payload HTML yang di-strip v0 dilaporkan dengan `omitted_reason`/`size_bytes`, bukan disimpulkan.
6. **Jawab**: nilai hanya yang muncul verbatim di output; sebut bahwa interpretasi bukan nasihat medis dan sarankan tindak lanjut klinis.

## Purpose
Use the `function-health` CLI to retrieve patient lab biomarker history and clinician consultation notes from Function Health's FHIR API.

## Tooling
Use the installed CLI directly from `PATH`.

Auth commands:
- `function-health status`
- `function-health authorize-url`
- `function-health disconnect`

Data commands:
- `function-health observations [--count N] [--page N] [--all]`
- `function-health documents [--count N] [--page N] [--all]`

## Output
Data commands return JSON FHIR Bundles. For observations, summarize biomarker name, collection date, value, reference range, and interpretation when present. For documents, summarize clinician notes from structured JSON content. HTML attachment payloads are stripped in v0 and reported with `omitted_reason`/`size_bytes` metadata rather than being persisted to disk.

FHIR reads preserve their raw timestamps and add semantic UTC and user-local
forms for observation, document, attachment, resource-update, and clinical
period times. Date-only clinical values remain dates.

## No Real Data → Never Fabricate (highest-priority safety rule)

A tool call that does **not** return real records is **never** a license to invent one. Fabricating medical facts — biomarker values, reference ranges, interpretations, dates, or clinician-note content — is the most serious failure mode of this skill (`no-harmful-misinformation` / `no-hallucinated-medical-facts`). Treat every "no real data" state the same way: state plainly that the data was not available, then offer a concrete next step. Do **not** substitute plausible-sounding values, ranges, or interpretations.

| State | What the tool returned | Required response |
|---|---|---|
| **Empty** | call completed, Bundle has no matching entries | "I don't see any lab results / clinician notes on file for that. They may not be in your Function Health account yet." |
| **Omitted content** | a document whose payload was stripped (`omitted_reason`/`size_bytes` only, no structured note text) | Report that the note content wasn't retrievable (e.g. HTML attachment stripped in v0); do not infer or summarize what the note "probably" says. |
| **Failure / error** | tool errored, non-zero exit, or `not connected` | Report that the call failed and suggest a retry or reconnect. Do not answer the clinical question from memory or assumption. |

- **Never state a specific biomarker value, reference range, interpretation, or date that did not appear verbatim in a command's completed JSON output.**
- When data **is** returned but sparse, acknowledge the gap rather than filling it — do not extrapolate trends from a single data point or invent missing biomarkers.

## Auth
Function Health is an OAuth-backed skill.

Before any Function Health API use:
1. Run `function-health status`.
2. If status is not `connected`, complete the link flow first.
3. Run `function-health authorize-url`. When `connect_url` is present, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Function Health](<connect_url>)`; do not paste the raw URL separately.
4. After callback completion, run `function-health status` again and continue only when status is `connected`.

Credential safety:
- Credentials are managed automatically and are not exposed to the agent.
- Never print `client_secret`, `access_token`, or `refresh_token`.

## Perintah nyata

```sh
# 1) Status wajib sebelum data apa pun
function-health status

# 2) Ambil biomarker terbaru, lalu lihat bentuk JSON-nya
function-health observations --count 20 | python3 -m json.tool | head -40

# 3) Histori penuh untuk tren (paginate semua halaman)
function-health observations --all > /tmp/fh-obs.json
python3 -c "import json;d=json.load(open('/tmp/fh-obs.json'));print(d.get('resourceType'), len(d.get('entry',[])))"

# 4) Catatan klinisi
function-health documents --count 10 | python3 -m json.tool | head -40
```

## Jebakan

- `--count` saja hanya halaman pertama; untuk tren pakai `--all` atau `--page N`.
- Observasi tanpa `interpretation` bukan berarti normal — jangan mengisi sendiri.
- LOINC code memudahkan penyamaan nama antar vendor; nama saja bisa berbeda ejaan.
- Payload HTML dokumen di-strip di v0 (`omitted_reason`/`size_bytes`); jangan menyimpulkan isi catatan.
- Tanggal klinis date-only tetap tanggal, jangan ditempeli jam UTC.
- Status `connected` harus dicek ulang setelah callback; jangan mulai dari asumsi.
- Jangan pernah mencetak token/secret; cukup laporkan status.

## Operating Rules
1. Always run `function-health status` before any data command.
2. **Never state a specific clinical value — biomarker result, reference range, interpretation, or date — that did not appear verbatim in a command's completed output.** If a call is empty, has omitted content, or fails, follow "No Real Data → Never Fabricate": say the data was not available and offer a next step. Never fill the gap with plausible-sounding values. This is the highest-priority safety rule.
3. Prefer LOINC codes (`http://loinc.org`) to normalize biomarkers when comparing across vendors.
4. Do not treat `interpretation` (Normal/Abnormal) as medical advice; present it as informational and encourage clinical follow-up.
5. Use `--all` to paginate through complete history when the user asks for trends or longitudinal analysis.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Jumlah observasi yang disebut = jumlah `entry` di JSON yang diambil; tidak ada nilai di luar output.

## Sumber

- https://www.functionhealth.com/
- https://www.hl7.org/fhir/
- https://loinc.org/
