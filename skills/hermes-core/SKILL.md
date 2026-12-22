---
name: hermes-core
description: "Use when merutekan tugas ke skill Hermes yang tepat."
version: 1.3.0
author: Hermes Agent
license: MIT
tags: [core, routing, protokol, mutu, meta]
triggers:
  - tugas berdiri sendiri dan belum jelas skill mana yang dipakai
  - menyentuh mutu skill: menulis, mengaudit, merapikan, mengarsipkan
  - butuh putusan "bisa dilaporkan / tidak" atau "boleh diklaim / tidak"
  - beberapa skill pendukung terlibat dan urutannya bisa salah
dependencies: []
metadata:
  hermes:
    category: core
    tags: [core, routing, protokol, mutu]
    related_skills: [hermes-skill-creator, hermes-agent-skill-authoring, skill-library-upgrade, deep-research]
---

# Hermes Core — protokol kerja & router skill

Satu tempat untuk: urutan kerja wajib, ambang bukti, dan **aturan kapan memuat skill mana**.
Berkas ini tidak menggandakan isi skill pendukung — bila prosedur sudah punya rumah, ia hanya menunjuk.

## When to use

- Tugas berdiri sendiri dan belum jelas skill mana yang harus dipakai (router).
- Menyentuh mutu skill: menulis, mengaudit, merapikan, mengarsipkan.
- Menuntut putusan "ini bisa dilaporkan / tidak" atau "klaim ini boleh diucapkan / tidak".
- Lebih dari satu skill pendukung terlibat dan urutannya bisa salah.
- **Bukan untuk:** tugas yang skill-nya sudah jelas (langsung muat skill itu); pekerjaan yang
  pengguna sudah merinci baris per baris; pertanyaan faktual satu langkah.

## Prasyarat

- `skills_list()` untuk index; `skill_view(name)` untuk badan skill.
- Direktori skill: `~/.hermes/skills/` — sumber kebenaran, satu kategori per huruf kecil.
- Ground truth aturan runtime: source tree lokal `/root/.hermes/hermes-agent/`. Bila dokumen dan source
  berbeda, **source menang**.
- Validator: `yaml_check.py` (frontmatter YAML), `skill_lint.py` (bagian wajib, panjang deskripsi),
  `benturan.py` (deskripsi kembar / routing ambigu).

## Aturan routing

1. **Pilih satu skill primer**, bukan lima. Skill lain disebut sebagai jalur, bukan disuruh dibaca.
2. **Deskripsi adalah kunci routing** — tapi badan tetap penting: eksperimen pada ~80K kandidat skill
   menunjukkan menyembunyikan badan skill menurunkan akurasi routing 37–44 poin persentase, dan
   deskripsi hasil distilasi badan masih 7–21 poin di bawah routing yang memakai semua field.
3. **Deskripsi kembar = routing ambigu** → jalankan `benturan.py`; perbaiki deskripsi atau gabung.
4. **Bila dua skill cocok** → pilih yang pemicunya lebih spesifik; yang lain jadi `related_skills`.
5. **Jangan menyalin prosedur** dari skill pendukung ke sini — dua kebenaran = cepat basi.

## Urutan kerja wajib

`INVENTARIS → RISET → ANALISIS GAP → KERJAKAN → QA → LAPORAN`.

- **INVENTARIS**: daftar apa yang ada (berkas, skill, endpoint) dengan alat, bukan ingatan.
- **RISET**: minimal 3 kueri nyata per objek; catat URL yang benar-benar dibuka. Buntu → tulis
  "tidak ada sumber relevan".
- **GAP**: bandingkan yang ada vs yang dibutuhkan; tulis bedanya satu baris per butir.
- **KERJAKAN**: artefak nyata di disk, bukan rencana.
- **QA**: jalankan validator yang relevan; 0 error sebelum lapor.
- **LAPORAN**: sebut apa yang **belum** diuji, bukan hanya yang berhasil.

## Ambang bukti

| Klaim | Bukti minimum |
|---|---|
| "berkas ada" | path + ukuran dari `read_file`/`search_files` |
| "sudah terpasang" | `skills_list` mengenalnya + berkas di disk |
| "uji lulus" | perintah + exit code + baris keluaran |
| "0 temuan" | perintah yang dijalankan + cakupannya |
| "sudah diperbaiki" | sebelum/sesudah, atau tes yang gagal-dulu-lalu-lulus |

Klaim sesi lain atau sub-agen = self-report, bukan fakta, sampai diperiksa.

## Contoh

- **Skill baru.** `skills_list()` → cek `benturan.py` → `skill_manage(create)` dengan deskripsi ≤58
  karakter berakhir titik → detail ke `references/` → `yaml_check` + `skill_lint` → lapor.
  Ada yang mirip? Gabung atau tukar `related_skills`, jangan buat dua yang sejenis.
- **Menilai "sudah terpasang".** Cek disk dengan alat native, cek ukuran, cek loader mengenalnya.
  Ternyata tidak ada → laporkan "0 berkas cocok", lalu perbaiki klaim itu.

## Edge case

- **Tidak ada skill yang cocok** → kerjakan langsung; catat bahwa celah skill ditemukan (kandidat skill baru).
- **Dua skill saling bertentangan** → yang lebih spesifik menang; catat konflik 1 baris.
- **Validator tidak tersedia** → sebut validator mana yang dipakai; jangan mengarang skor.
- **Tugas sangat panjang** → pecah; tiap potongan punya bukti sendiri.
- **Sumber web bertentangan dengan source lokal** → source lokal menang untuk perilaku runtime.
- **Frontmatter massal** → validasi YAML sebelum dan sesudah (pernah merusak 81 frontmatter di mesin ini).

## Guardrail

- Jangan mengklaim "sudah diuji" tanpa baris keluaran.
- Jangan mass-edit deskripsi tanpa `yaml_check` sebelum/sesudah.
- Jangan menghapus permanen: arsipkan ke `skills-arsip/<nama>/` dengan `restore.sh` + alasan tertulis.
- Jangan menulis "sudah diteliti" tanpa URL sumber.
- Jangan memuat banyak skill sekaligus "untuk aman" — boros konteks dan mengaburkan pilihan.

## Kriteria selesai

- Tiap klaim load-bearing punya label bukti dan menempel ke keluaran nyata (perintah + hasil / path + angka).
- Bila menyentuh skill: `yaml_check` lulus, `skill_lint` 0 masalah, `benturan` tidak bertambah.
- Bila menyentuh state: backup ada, arsip idempoten, hasil bisa direproduksi sekali lagi.
- Laporan menyebut apa yang belum diuji.

## Sumber

- `https://arxiv.org/abs/2603.22455v5` — SkillRouter, benchmark ~80K skill: menyembunyikan badan skill
  menurunkan akurasi routing 37–44 poin persentase; deskripsi dari badan masih 7–21 poin di bawah
  routing semua-field (dibuka 2026-12-21).
- `https://agentskills.io/specification` — progressive disclosure: metadata ~100 token, instruksi
  < 5.000 token, `SKILL.md` < 500 baris, `name` ≤ 64 char, `description` ≤ 1024 char (dibuka 2026-12-21).
- `https://hermesagent.com/docs/user-guide/features/skills` — `~/.hermes/skills/` sumber kebenaran,
  `skills.index_desc_limit` default 60 karakter (dibuka 2026-12-21).
