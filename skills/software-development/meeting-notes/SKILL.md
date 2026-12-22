---
name: meeting-notes
description: "Use when messy meeting notes must become minutes."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [meeting, minutes, decisions, action-items, transcript, summary]
triggers:
  - "transkrip atau catatan rapat yang berantakan perlu jadi notulen"
  - "butuh daftar keputusan, action item dengan pemilik dan tenggat"
  - "ingin ringkasan 3 menit bagi yang tidak ikut rapat"
metadata:
  hermes:
    category: software-development
---
# Meeting notes

Turn messy meeting notes into minutes that let someone who missed the meeting catch up in 3 minutes — and let attendees know exactly what they owe.

## When to Use

- Use when the user pastes meeting transcripts or rough notes and asks for minutes or a summary.
- Use when decisions and action items need owners and deadlines assigned.
- Butuh notulen yang memuat keputusan afirmatif, action item dengan pemilik/tenggat, dan pertanyaan terbuka.

- Bukan untuk: transkripsi audio (pakai `audio-transcriber`), ringkasan rapat dari Teams/Google Meet terjadwal (pakai `teams-meeting-pipeline`), atau mengekstrak action item dari kontrak/dokumen panjang (pakai `document-to-action-items`). Jangan mengarang isi rapat yang tidak ada di catatan.

## Alur kerja

1. **Baca catatan mentah**: temukan "apa yang akhirnya diputuskan" dulu, lalu alasan di belakangnya. Notulen mencatat kesimpulan dan titik perselisihan, bukan seluruh diskusi.
2. **Bagi ke tiga keranjang**:
   - **Decisions**: satu per baris, "Decided to do X", bukan "Discussed X".
   - **Action items**: tiap item wajib pemilik + tenggat; tanpa nama → `[unassigned]`, tanpa tanggal → `[TBD]`.
   - **Open questions**: belum diputuskan; sebut apa yang menghambat dan siapa pemilik langkah berikutnya.
3. **Conclusion first**: buka dengan ≤3 baris "what this meeting decided", lalu uraikan tiga keranjang.
4. **Self-check**: apakah tiap action punya pemilik? tenggat? keputusan berbentuk afirmatif? open question punya next step? Tandai yang "tidak", jangan ditutupi.
5. **Tulis** dalam format di bawah; tandai fakta yang hilang `[to confirm]`.

## Perintah nyata

```sh
# periksa action item tanpa pemilik/tenggat di notulen markdown
rg -n '^\s*[-*] \[ \] \[(unassigned|TBD)\]' minutes.md
rg -n '^\s*[-*] \[ \]' minutes.md | rg -v '\[(unassigned|TBD)\]|due|deadline' || true

# cari kalimat yang masih berupa "discussion", bukan keputusan
rg -n -i 'discussed|membahas|dibahas' minutes.md
```

```sh
# hitung keputusan dan action item
rg -c '^### Decisions' minutes.md; rg -c '^- \[ \]' minutes.md
```

## Template

```md
## Meeting minutes

**Bottom line**: [≤3 baris: apa yang diputuskan].

### Decisions
- Decided to [X] because [reason stated in notes].

### Action items
- [ ] [owner]: [task], due [date or TBD]

### Open questions
- [issue] — blocking [what], next step owned by [who or unassigned].
```

## Contoh

Input: `...James said the login page is too slow, Maria suggested adding a cache layer, everyone agreed it's worth a pilot; draft the proposal by next Wednesday; pricing strategy still open, invite Finance next time...`

```md
## Meeting minutes (example)

**Bottom line**: The team agreed to pilot a cache layer. Pricing remains open.

### Decisions
- Pilot a cache layer for the login page.

### Action items
- [ ] [unassigned]: draft the caching proposal, due next Wednesday `[date to confirm]`
- [ ] [unassigned]: invite Finance next time, deadline [TBD]

### Open questions
- Pricing strategy remains open. Confirm who will invite Finance and when.
```

## Aturan kerja

- Do not fabricate. Nama, tanggal, angka yang tidak ada di catatan tidak boleh muncul; tandai `[to confirm]`.
- Do not editorialize. Bukan "usulan Maria tampak goyah" — hanya "usulan Maria ditolak karena …" bila alasannya disebut.
- Patuhi `[unassigned]`/`[TBD]` untuk yang hilang; jangan mengarang.
- Kompres detail diskusi sebelum membuang fakta materiil.
- Targetkan ~sepertiga transkrip panjang; untuk catatan pendek, pertahankan keputusan/action/open question walau hasil lebih panjang.
- Notulen mencatat keputusan, bukan konsensus: bila hanya "dibahas", tulis sebagai open question.

## Jebakan

- ❌ **Chronological minutes**: memutar ulang dua jam diskusi berurutan sama dengan tidak mengorganisir.
- ❌ **Dropping an action karena pemiliknya tidak ada**: simpan sebagai `[unassigned]` dan tandai.
- ❌ **Decisions written as discussion**: "membahas kelayakan cache" — rapat mengadopsinya atau tidak? Notulen butuh pernyataan afirmatif.
- ❌ **Invented details**: menebak tanggal atau nama mengubah notulen jadi fiksi.
- Hanya bekerja dari catatan yang diberikan; tidak bisa ikut rapat, memulihkan audio, atau menyelesaikan nama yang tidak pernah dicatat.
- Action item tanpa pemilik tetap ditandai, bukan dihapus.

## Verifikasi

- Tiap baris di Decisions berbentuk "Decided to …"; tiap action punya pemilik dan tenggat (atau penanda).
- `rg` untuk `discussed` di bagian Decisions menghasilkan nol.
- Bandingkan dengan catatan: tidak ada nama/tanggal yang tidak ada di sumber.
- Jalankan 2× pada input sama; tiga keranjang dan penanda harus konsisten.

## Rujukan

- references/asli.md

## Sumber

- https://github.com/sickn33/antigravity-awesome-skills/tree/main/skills/meeting-notes
- https://github.com/sickn33/antigravity-awesome-skills/blob/main/plugins/agentic-awesome-skills-claude/skills/meeting-notes/SKILL.md
