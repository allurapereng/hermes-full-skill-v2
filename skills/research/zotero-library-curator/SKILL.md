---
name: zotero-library-curator
description: "Use when auditing Zotero duplicates and tag hygiene."
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, zotero, library-audit, dedupe, tags, research-hub]
triggers: ["audit my Zotero library", "find duplicate DOIs in Zotero", "tag hygiene report", "which collections are bloated", "propose a Zotero cleanup plan"]
dependencies: [zotero-skills, research-hub]
metadata:
  hermes:
    category: research
---

# Zotero Library Curator (audit only)

Satu lapis baca-saja di atas `zotero-skills`: membaca pustaka Zotero lewat local
API atau CLI `research-hub`, menjalankan pemeriksaan kebersihan, lalu mengeluarkan
**rencana pratinjau**. Skill ini TIDAK melakukan create/update/delete. Semua CRUD
didelegasikan ke `zotero-skills` atau `research-hub zotero ... --apply`.

## When to use

- "Audit my Zotero library" / "Find duplicate DOIs in Zotero".
- "Find Zotero items missing required tags" / "Propose a tag hygiene cleanup plan".
- "Generate a Zotero cleanup preview before I apply anything".
- "Which Zotero collections are bloated or under-used?"
- Ada `.research_hub/dedup_index.json` atau `.research_hub/clusters.yaml` yang perlu
  ditindaklanjuti menjadi laporan.

**Bukan untuk:** menambah/mengubah/menghapus item (pakai `zotero-skills`); backfill
tag/notes item yang sudah masuk klaster (`research-hub zotero backfill`); operasi
tingkat klaster (`research-hub clusters`); mencari satu makalah tertentu; memutuskan
merge atau hapus atas nama user.

## Langkah kerja

1. **Cek runtime (wajib dulu).** Minimal satu ada: `zotero-skills` atau CLI
   `research-hub`. Verifikasi `research-hub doctor`. Local API berjalan di
   `http://localhost:23119/api/` dan harus diaktifkan di Settings → Advanced →
   "Allow other applications on this computer to communicate with Zotero"; tanpa itu
   setiap permintaan dibalas **403 Forbidden**. Jangan mengubah preferensi Zotero
   sendiri — minta user mengaktifkannya.
   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' "http://localhost:23119/api/users/0/items?limit=1"
   ```
2. **Kumpulkan input berurutan biaya:** `.research_hub/dedup_index.json` (indeks DOI/
   judul) → `.research_hub/clusters.yaml` (peta koleksi→klaster) → local API
   (list items/collections/tags, read-only) → laporan `.research_hub/backfill-*.md`.
3. **Jalankan 5 pemeriksaan** (pilih subset sesuai permintaan): duplikat DOI, item
   tanpa tag wajib, mismatch klaster lintas koleksi, kebersihan tag, koleksi bengkak/
   jarang. Detail tiap cek: `references/audit-checks.md`.
4. **Tulis laporan pratinjau** memakai `references/report-template.md`: satu bagian
   per cek yang menghasilkan temuan + bagian "Suggested follow-ups" berisi perintah
   konkret.
5. **Buka "Suggested follow-ups" dengan pengingat backup** sebelum menyarankan
   `--apply`: tutup Zotero, salin direktori data (`zotero.sqlite` + `storage/`).
   Jangan andalkan ekspor/impor RDF — re-impor membuat item key baru dan memutus
   tautan sitasi Word/LibreOffice.
6. Jika 0 temuan: cetak satu baris OK dan berhenti. Setiap laporan wajib menyebut
   cakupan `<N> / <total>` agar scan sebagian tidak dikira audit penuh.

## Contoh

```bash
research-hub doctor
research-hub zotero backfill --tags --notes        # pratinjau dulu, --apply hanya setelah backup
```

```bash
# baca item read-only via local API (format JSON, tanpa auth)
curl -s "http://localhost:23119/api/users/0/items?limit=5&format=json"
curl -s "http://localhost:23119/api/users/0/collections?format=json"
```

```text
[zotero-library-curator] 412 / 3.870 item diaudit
  1. Duplikat DOI: 7 grup (contoh 10.1038/s41586-021-03819-2 -> 2 item)
  2. Tag wajib hilang: 31 item tanpa tag "to-read"
  3. Bloat: koleksi "Inbox" 1.204 item (31% pustaka)
  Suggested follow-ups: research-hub zotero backfill --tags --notes  (pratinjau)
  Back up first: tutup Zotero, salin zotero.sqlite + storage/
```

## Edge case

- **Local API 403** → fitur belum diaktifkan di preferensi Zotero; minta user
  mengaktifkan, jangan mengubah setelan sendiri.
- **Hanya sebagian pustaka diaudit** → selalu tulis cakupan `<N> / <total>`; respons
  local API tidak dipaginasi secara default, jadi batasi sendiri dengan `limit`.
- **Dedup index basi** → item baru tidak ada di indeks; fallback ke local API hanya
  untuk item yang belum terindeks.
- **DOI sama tetapi metadata beda** → laporkan sebagai kandidat merge, bukan
  keputusan hapus. Di Zotero, merge mempertahankan koleksi dan tag dari kedua item;
  menghapus salah satunya justru menghilangkan data itu.
- **Deteksi duplikat Zotero hanya memakai judul/DOI/ISBN + tahun (±1) + kreator**
  dan hanya di dalam satu pustaka; item di group library terpisah tidak terdeteksi.
  Zotero belum bisa menandai false positive sebagai "bukan duplikat" — laporkan
  sebagai belum terselesaikan, jangan dipaksakan.
- **Zotero 10+ menerima write lewat local API key**; skill ini tetap read-only dan
  tidak boleh memakai jalur itu.
- **`zotero-skills` tidak terpasang** → berhenti dan jelaskan jalur setup; jangan
  memasang dependensi hanya karena ada permintaan audit.

## Guardrail

- JANGAN panggil endpoint create/update/delete Zotero, termasuk lewat local API key.
- JANGAN rename/trash otomatis; usulkan lalu serahkan ke `zotero-skills` atau
  `research-hub zotero backfill --apply` dengan persetujuan user.
- JANGAN mencetak API key atau membaca berkas kredensial.
- JANGAN menulis ke luar `.research_hub/`; vault tetap milik user.

## Kriteria selesai

- Laporan pratinjau memuat ≥1 temuan atau satu baris OK eksplisit.
- Cakupan audit (`N/total`) tercantum; setiap temuan punya usulan perbaikan.
- Tidak ada panggilan tulis; pengingat backup ada di bagian follow-up.

## Detail references

- `references/audit-checks.md` — rincian 5 pemeriksaan.
- `references/report-template.md` — template laporan pratinjau.
- `references/prerequisite-check-do-this-first.md` — verifikasi runtime.

## Sumber

- https://www.zotero.org/support/dev/web_api/v3/local_api — base URL, pref 403,
  read tanpa auth, write butuh local API key (Zotero 10+), user ID `0`, Atom 501.
- https://www.zotero.org/support/duplicate_detection — kriteria duplikat (judul/DOI/
  ISBN, tahun, kreator), merge mempertahankan koleksi/tag, false positive belum bisa
  ditandai.
- https://github.com/WenyuChiou/research-hub/blob/master/skills/zotero-library-curator/SKILL.md
  — sumber kanonik; nama skill ini ada di katalog upstream tanpa awalan `research-hub-`.
- https://github.com/WenyuChiou/research-hub/blob/master/docs/cli-reference.md
