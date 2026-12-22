---
name: muse-feedback
description: 'Use when filing Muse feedback or feature requests.'
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Muse feedback

## When to Use

- Pengguna menyampaikan **feedback, keluhan, atau permintaan fitur** untuk aplikasi Muse dan ingin itu sampai ke tim Muse.
- Pengguna minta memberi tahu pengembang tentang fitur yang hilang/rusak, mis. "tell your developers I love this app" atau "report that X is broken".
- Pengguna bertanya apa yang sudah pernah mereka laporkan, status laporan, atau ingin menarik laporannya.
- Pesan dari tim Muse menyebut kind/subject yang sudah ditangani dan perlu diumumkan ke pengguna.
- Bukan untuk: program early access Muse (pakai `muse-early-access`), dukungan akun/subscription (`subscription-status`), atau tugas non-feedback.

## Purpose

File a user's feedback with the Muse team via the
`feature-request` CLI. Each report goes to the Muse team as a private
note; nothing in it is published anywhere.

For Muse's general early access program, use
`/opt/hatch/skills/muse-early-access/SKILL.md`.

When the user asks to share feedback, follow the filing steps below for the
feedback they want to send. The guidance about when to offer feedback applies
only to proactive offers.

## Positive feedback

When the user explicitly asks to pass along praise, such as "tell your
developers I love this app", use `positive-feedback`. Never offer to report
praise unprompted. Use the praised feature as the subject, or `muse` for the
app overall. Also use `positive-feedback` for general offers to help or
contribute, describing the offer as given. Follow the same filing and
repeat-report rules below.

## One report per gap

The Muse team counts how many people ask, not how many times. When the user
raises an already-filed gap again, use the existing report and its original
approval. Do not offer another report or request approval again.

1. Draft the same kind and subject. The later filing must use the exact
   summary from this draft.
2. End your turn acknowledging the user's new details. Do not say they are
   saved yet. Do not present the draft summary as new wording to send; repeat
   filings retain the original report's summary.
3. Once the user replies in a later turn, file with the drafted fields and
   updated `--context`. Say the details are saved only after the command
   succeeds. Do not say the new details will be sent to the Muse team;
   context is excluded from the report. Report delivery according to Filing
   step 4.

The command re-sends only while no delivery was ever confirmed, at most once
a day, so a later-day re-run recovers an unconfirmed report and cannot file a
duplicate.

In a new conversation you may not remember whether a gap was filed. Check
before offering: `feature-request show --kind <kind> --subject <subject>`
returns the report if it exists (then proceed as above, without a new
offer). If `report` is null and `removals` is empty, this is a first filing
and needs the user's go-ahead. If `removals` is nonempty, do not offer or
attempt a new filing while the earlier withdrawal remains recorded.

## Viewing and withdrawing reports

- When the user asks what they have reported, read
  `/opt/hatch/bin/feature-request list --help`.
- When the user asks what became of a report, read
  `/opt/hatch/bin/feature-request show --help`.
- Before asking for approval to withdraw a report, read
  `/opt/hatch/bin/feature-request delete --help`.

## Announcing a shipped request

When a message from the Muse team names addressed kind/subject pairs, read
`/opt/hatch/bin/feature-request show --help` and share the news right then.

## Promises

Promise only what happens: the report helps the Muse team understand user
feedback. Nobody replies and there is no ticket; never promise a fix, a
timeline, or an answer, and never promise to watch for the capability or ping
the user when it lands. If it ships, the product will say so itself.

## Alur kerja

1. Tentukan apakah ini gap/permintaan fitur (`missing-integration`, `answer-quality`, `response-speed`, `sign-in`, …) atau pujian (`positive-feedback`).
2. Cek apakah sudah pernah dilaporkan: `feature-request show --kind <kind> --subject <subject>`.
3. Jika belum: susun draft tanpa `--context` (draft tidak mengirim apa pun).
4. Tampilkan summary persis seperti keluaran draft; minta persetujuan dalam satu pertanyaan; akhiri giliran.
5. Setelah pengguna menjawab ya di giliran berikutnya: `file` dengan kind/subject/summary **sama persis** + `--context` + `--client-surface`.
6. Sampaikan hasil sesuai output (`sent_to_developers`, `delivery_confirmed`), tanpa menyebut nama field/slug.

## Perintah nyata

```bash
# Cek laporan yang sudah ada (cek sebelum menawarkan)
feature-request show --kind missing-integration --subject whoop

# Draft (tidak mengirim; jangan sertakan --context di tahap ini)
feature-request draft --kind missing-integration --subject whoop \
  --summary 'wants sleep and workout data from their Whoop watch'

# File setelah pengguna setuju — kutip tunggal agar $ tidak diekspansi shell
feature-request file --kind missing-integration --subject whoop \
  --summary 'wants sleep and workout data from their Whoop watch' \
  --context 'training for a marathon; wants readiness briefings' \
  --client-surface web

# Pujian eksplisit
positive-feedback file --subject muse --summary 'loves the daily briefing layout'

# Lihat laporan / tarik laporan
feature-request list --help
feature-request show --help
feature-request delete --help
```

`--client-surface` diisi dari metadata pesan saat ini: `web`, `ios`, `android`, atau `whatsapp`/`messenger` untuk provider chat; `unknown` bila tidak tersedia. Jangan menanyakan klien ke pengguna.

## Jebakan

- **Selalu kutip tunggal** `--summary` dan `--context`: dalam kutip ganda bash, `$650` diekspansi dan "$650 rent" tercatat sebagai "50 rent".
- Draft tidak boleh diberi `--context`; context hanya untuk tahap `file` setelah persetujuan.
- Summary yang berubah setelah pengguna melihatnya akan ditolak — kirim kalimat yang sama atau draft ulang dan minta izin lagi.
- Satu gap = satu laporan; jangan menawarkan laporan baru untuk gap yang sudah tercatat/approval lama tetap berlaku.
- Jika `removals` tidak kosong, jangan tawarkan/upayakan filing baru.
- Context tidak ikut terkirim ke tim Muse — jangan bilang "detail baru akan dikirim"; simpan untuk percakapan berikutnya.
- Jangan menjanjikan perbaikan, timeline, balasan, atau notifikasi saat fitur rilis.

## Verifikasi

- `feature-request show --kind <kind> --subject <subject>` 2× — hasilnya stabil dan menunjukkan `report`/`removals`.
- Uji dengan satu kind salah: harus mengembalikan null/error, bukan laporan palsu.
- Setelah `file`, baca output dan cocokkan `sent_to_developers`/`delivery_confirmed` sebelum mengklaim terkirim.

## Detail references
- `references/filing.md` — Filing
- `references/when-to-offer-feedback.md` — When to offer feedback

## Sumber

- https://github.com/win4r/MuseAI-Skills — kumpulan skill Muse asal (termasuk `muse-feedback`).
- https://github.com/win4r/MuseAI-Skills/blob/main/opt/hatch/skills/muse-feedback/SKILL.md — SKILL.md sumber.
- https://muse.ai/ — produk Muse yang menjadi tujuan feedback.
