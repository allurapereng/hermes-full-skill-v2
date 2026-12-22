---
name: boring-marketing-email-sequences
description: 'Use when drafting lifecycle and sales email sequences.'
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [email, sequence, lifecycle, deliverability, esp, can-spam]
triggers:
  - "draft lifecycle atau sales email sequence (welcome, nurture, quote follow-up, re-engagement)"
  - "menentukan ritme 4/7/10+ email beserta hari kirim dan aturan berhenti"
  - "cek deliverability domain sebelum mengirim (SPF/DKIM/DMARC)"
  - "menulis email pendek < 80 kata dengan subjek dan preview yang benar"
metadata:
  hermes:
    category: software-development
---

# Boring marketing email sequences

## When to use

- Menyusun urutan email untuk welcome, nurture, quote follow-up, re-engagement, atau post-purchase.
- Menentukan jumlah email, jadwal hari, dan trigger berhenti untuk segmen tertentu.
- Bukan untuk: email satu kali/cold outbound (`boring-marketing` cold-outbound ada di references), SMS/teks saja, atau kampanye iklan berbayar (`boring-marketing-meta-ads`).

## Alur kerja

1. **Tentukan tipe & segmen**: welcome / nurture / conversion / launch / re-engagement / post-purchase / local quote follow-up.
2. **Pilih kerangka**: 4-email fast track, 7 standard, atau 10+ considered; lihat daftar di bawah.
3. **Tentukan bridge logic**: satu sinyal yang dicek (~3 menit), satu tawaran konkret (video 2 menit, audit singkat).
4. **Tulis brief** (`campaigns/<sequence-name>/brief.md`): goal, tipe, segmen, bridge, preflight, ESP, timeline.
5. **Tulis email satu per satu** di `emails/{nn}-{purpose}.md`; tiap email < 80 kata, subjek < 50 char, preview pelengkap.
6. **Cek deliverability** domain sebelum jadwal kirim; catat hasil di brief ("not run, no sending domain yet" bila belum ada domain).
7. **Validasi ringkasan** `sequence-summary.json` terhadap schema.
8. **Pasang aturan kirim/berhenti** (domain terpisah, ~20–30 kontak baru/hari, stop saat klik/balas) dan kepatuhan CAN-SPAM.

## Alur

- **Consults done, treatment not started.** Patients who sat for an implant consult and
- **Inquiries that never booked the consult.** A short booking sequence.
- **No-shows on booked appointments.** Confirmations, reminders and a same-day rebook
- **Openers tied to a signal**, one per signal you can check in about 3 minutes per
- **A concrete, low-friction offer**: a 2-minute video of their phone line or site as a
- **A 4 to 5 touch sequence** over about 3 weeks. Every email under 80 words, plain
- **Send and stop rules with numbers**: a separate sending domain, about 20 to 30 new
- **Compliance**: CAN-SPAM covers business email too. A real mailing address, a plain
- Grind two steps finer. Pull one shot. Taste.
- Still sour? One step finer again. The shot should slow down noticeably.
- Example
- Limitations

## Aturan kerja

- **4-email fast track** (days 0/1/3/5): DELIVER, VALUE, BRIDGE + SOFT PITCH, DIRECT PITCH.
- **7 standard** (days 0/2/4/6/8/10/12): DELIVER, CONNECT, VALUE, VALUE, BRIDGE, SOFT
- **10+ considered** (days 0-21+): proof emails (a case walk-through, the method, objection
- **Conversion:** OPEN, DESIRE, PROOF, OBJECTION, URGENCY (only if real), CLOSE, every 2
- **Launch:** optional SEED (days -3/-1), cart open twice (day 0 morning and evening,
- **Re-engagement:** define "cold" on **clicks, not opens** (Apple Mail Privacy Protection
- **Post-purchase:** ACCESS, QUICK START, FIRST WIN, DEPTH, COMMUNITY or REVIEW ASK, NEXT
- **Nurture:** about weekly, value with a standing soft CTA. A holding pattern, not a
- **Text and email split the work.** Text for speed and one-line replies, email for the
- **Front-load quote follow-up.** In Level's quote dataset (794 contractor companies,
- **Ask every customer for a review, every job.** In BrightLocal's Local Consumer Review
- **A named person signs it** ("Marcus, the tech who quoted your water heater"), and every
- **The missed-call setup and the review system** belong to `/boring-marketing-speed-to-lead` and
- **Specificity beats curiosity tricks.** The old playbook ("." as a subject, "quick
- **Write for the AI inbox layer.** Gmail and Apple summarize emails and rewrite previews.
- **The three variants:** A, direct and specific (the default pick); B, an angle shift

## Perintah nyata

```sh
bash ${CLAUDE_SKILL_DIR}/scripts/deliverability_check.sh <domain> [dkim_selector ...]
```

```sh
# Struktur folder satu kampanye
./campaigns/<sequence-name>/
  brief.md                  goal, type, segment, bridge logic, preflight result
                            (or "not run, no sending domain yet"), ESP status, timeline
  sequence-summary.json     conforms to start-here/references/schemas/email-sequence-summary.schema.json
  emails/
    01-delivery.md          {nn}-{purpose}.md, zero-padded, purpose in kebab-case
    02-connection.md        (welcome: delivery, connection, quick-win, value-story, bridge,
    ...                      soft-pitch, direct-pitch · conversion: open, desire, proof,
                             objection, urgency, close · local: quote-sent, quote-check,
                             quote-objection, quote-ask, quote-close, review-text, ...)
  texts/                    local sequences only: {nn}-{purpose}.md, same frontmatter
```

```sh
# Cek pengiriman: SPF, DKIM, DMARC untuk domain pengirim
bash ${CLAUDE_SKILL_DIR}/scripts/deliverability_check.sh contoh.com

# Lihat isi kampanye + validasi jumlah email terhadap ringkasan
ls campaigns/<sequence-name>/emails/ | wc -l
python3 -c "import json;d=json.load(open('campaigns/<sequence-name>/sequence-summary.json'));print(d)"
```

Contoh email (gaya yang dituju):

```
If your espresso tastes sour, the fix is usually 30 seconds away.

Sour means under-extracted, and most of the time that's grind size, not your beans or
your machine.

1. Grind two steps finer. Pull one shot. Taste.
2. Still sour? One step finer again. The shot should slow down noticeably.

You're not chasing a number, you're chasing the moment the sourness drops away.

Thursday: why flat cappuccinos are a texturing problem, not a milk problem.

<sender name>

P.S. Stuck after step 2? Reply with your grinder model. I read every reply.
```

## Jebakan

- Subjek harus di bawah ~50 karakter; preview melengkapi, tidak mengulang; tanpa ALL CAPS, tanpa trik "."
- Email > 80 kata di sequence lokal kehilangan balasan; potong, jangan tambah paragraf.
- "Cold" diukur pada klik, bukan buka (Apple Mail Privacy Protection membuka palsu).
- Domain kirim terpisah dan ~20–30 kontak baru/hari; jangan pakai domain utama.
- CAN-SPAM berlaku untuk email bisnis: alamat surat nyata + cara berhenti berlangganan yang jelas.
- URGENCY hanya jika benar-benar nyata; urgensi palsu merusak balasan di email berikutnya.
- Menulis untuk layer AI inbox: Gmail/Apple merangkum dan menulis ulang preview; kalimat pertama harus berdiri sendiri.
- Sequence berhenti saat klik/balas/tutup; tanpa aturan stop, prospek menerima email berikutnya setelah membeli.

## Rujukan

- references/asli.md
- references/cold-outbound.md
- references/deliverability-2026.md
- references/esp-apis.md
- references/local-templates.md
- scripts/deliverability_check.sh

## Verifikasi

- Jalankan `scripts/deliverability_check.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Jumlah file `emails/*.md` = daftar `steps` di `sequence-summary.json`; tiap subjek < 50 char dan tiap email < 80 kata.

## Sumber

- https://developers.kit.com/
- https://resend.com/docs
- https://www.law.cornell.edu/uscode/text/15/7701
- https://support.google.com/mail/answer/81126
