---
name: simple-english
description: 'Use when rewriting text in ASD-STE100 Simple English.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [technical-writing, asd-ste100, controlled-language, plain-english, docs]
triggers: [simplified technical english, ASD-STE100, tulis manual teknis, pendekkan kalimat docs]
dependencies: [python3, grep]
metadata:
  hermes:
    category: creative
    tags: [technical-writing, asd-ste100, controlled-language, plain-english, docs]
    related_skills: [humanizer, documentation-lookup, runbook-creation]
---

# Simple English: Write Like an Aerospace Manual

## When to Use
Rewrite text to ASD-STE100 Simplified Technical English.

- User minta teks teknis (docs, README, pesan error, runbook) ditulis ulang agar tidak bisa disalahpahami pembaca L2.
- Kalimat panjang, sinonim berputar, hedge, dan frasa dekoratif harus dihapus dari dokumentasi.
- Butuh pengecekan kepatuhan keras atas permintaan yang menyebut STE/ASD-STE100 atau audit dokumen manual.

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: copy marketing, blog dengan suara brand, atau naskah persuasi — STE menghapus persuasi secara desain (lihat bagian Limits).

Write technical text with the rules of ASD-STE100 Simplified Technical English. STE is the controlled language that aerospace and defense manufacturers use for maintenance documentation. The rules exist so that a tired reader who is not a native English speaker cannot misread an instruction. They remove the usual signs of AI-generated text as a side effect: long sentences, synonym rotation, hedges, filler, and decorative clauses.

Write for that tired reader. Each sentence must survive one read.

## Two Modes

| Mode | When | What you apply |
|---|---|---|
| **Pragmatic** (default) | Docs, READMEs, error messages — the user wants clear text | All structural rules. Domain words stay ("idempotent", "webhook"). |
| **Strict** | The user names STE, ASD-STE100, or compliance | Structural rules + full vocabulary discipline, and tell the user that full compliance needs the official dictionary (free at asd-ste100.org). |

## Step 1: Classify the Text

| | Procedural (instructions) | Descriptive (explanations) |
|---|---|---|
| Purpose | Tell the reader what to do | Explain what a thing is or does |
| Verb form | Imperative: "Install the pump." | Simple present/past/future |
| Sentence limit | **20 words** (Rule 5.1) | **25 words** (Rule 6.3) |
| Unit rule | One instruction per sentence (5.2) | One topic per paragraph (6.5), max six sentences per paragraph (6.6) |

Do not mix the two in one passage. A "Getting started" section is procedural. An "Architecture" section is descriptive. A note inside a procedure is descriptive (25-word limit, no imperative).

## Untouchables

These are technical names (Rules 1.5, 8.6). Leave them exact, even when they break vocabulary rules:

- Code blocks, inline code, identifiers, CLI commands, flags, file paths
- Quoted error messages and log lines
- Product names, API endpoint names, config keys
- Numbers with units — each counts as one word in the sentence limit

## Alur kerja

1. Tentukan jenis teks dulu (procedural/descriptive) dan mode (pragmatic/strict).
2. Tandai istilah teknis yang tidak boleh diubah (code, path, nama produk, pesan error).
3. Pecah kalimat >20/25 kata; satu instruksi satu kalimat; satu topik satu paragraf.
4. Ganti kata panjang/hedge (**ensure → make sure**, "in order to" → "to", "may" → "can").
5. Pindahkan klausa `if/when` ke awal kalimat, sebelum perintah.
6. Jalankan self-check di bawah; baru kirim.

## Perintah nyata

```bash
# 1. kalimat terpanjang (approx: split on . ! ?)
python3 - <<'EOF'
import re
t = open("doc.md").read()
sents = [s.strip() for s in re.split(r'(?<=[.!?])\s+', t) if s.strip()]
for s in sorted(sents, key=lambda x: len(x.split()), reverse=True)[:5]:
    print(len(s.split()), "|", s[:110])
EOF

# 2. pola terlarang: kontraksi, have been, should, semicolon, -ing setelah koma
grep -nE "('[a-z]+|has been|have been|should|;|\bif\b|\bwhen\b)" doc.md

# 3. kalimat pasif / hedge yang umum
grep -niE "\b(may|might|could|possibly|utilize|ensure|prior to|in order to|allow)\b" doc.md
```

## Self-Check Before You Deliver

This step is not optional. Run these four checks on your draft:

1. Count words in your three longest sentences. Over the 20/25 limit → split them.
2. Search your draft for: `'ll`, `'re`, `'s` (contraction), `has been`, `have been`, `should`, `-ing` verbs after a comma, semicolons.
3. Search for every `if` and `when`. Each one stands at the START of its sentence, before the command. "Increase the timeout if the network is slow" → "If the network is slow, increase the timeout."
4. Search for the verbs you did NOT pick in Your Task step 3 (the check/verify/confirm set). Replace every hit with your chosen verb.

Fix what you find, then deliver. For a full audit, run `references/checklist.md`.

## Limits

STE is for technical facts and instructions. Do not apply it to marketing copy, blog voice, or brand writing — it deletes persuasion by design. When a user asks for STE on marketing text, say so and offer it for the docs instead.

This skill is an unofficial aid. It is not affiliated with or endorsed by ASD or STEMG, and no tool can guarantee STE compliance. ASD-STE100 is a registered trademark of ASD. The official standard is a free download at asd-ste100.org.

## Jebakan

- **Menghitung kata di dalam code block** — code/path/flag tidak dihitung sebagai kata biasa; jangan pecah perintah CLI hanya karena "kalimat" panjang.
- **Menghapus istilah domain** — "idempotent", "webhook", "lease" tetap dipakai; STE membolehkan technical names.
- **Menerapkan batas 20 kata ke deskripsi** — deskripsi limitnya 25, prosedur 20. Salah kelas = mengubah teks yang sudah benar.
- **Mengganti semua "should" dengan "must"** — itu mengubah tingkat kewajiban. "should" di STE hanya untuk rekomendasi; pakai "must" hanya untuk keharusan.
- **Menerapkan ke marketing copy** — hasilnya kaku dan kehilangan persuasi; tolak dengan sopan dan tawarkan untuk docs.
- **Menganggap alat bisa menjamin compliance** — kamus resmi ASD-STE100 tetap diperlukan untuk mode strict; katakan itu ke user.
- **Semicolon dihapus tapi kalimat jadi ambigu** — pecah jadi dua kalimat pendek, jangan gabung dengan "and".
- **"If" di tengah kalimat** — mudah terlewat; sapu dengan grep, bukan dengan mata.

## References

- `references/checklist.md` — full verification pass with searchable patterns, for check mode and final audits
- `references/use-cases.md` — long-form adaptations: error messages, runbooks, incident reports, commits, UI copy, i18n
- `references/the-rule-catalog.md` — THE RULE CATALOG
- `references/vocabulary-discipline.md` — VOCABULARY DISCIPLINE
- `references/full-example.md`
- `references/your-task.md`
- `references/how-to-use-it-in-hermes.md`
- `references/beyond-documentation.md`

## Verifikasi

- Hitung ulang tiga kalimat terpanjang sesudah edit: ≤20 (prosedur) / ≤25 (deskripsi).
- `grep -nE "('[a-z]+|has been|have been|should|;)" doc.md` → tidak ada hit.
- Uji satu kalimat sengaja salah (mis. 30 kata) dan pastikan self-check menandainya.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.asd-ste100.org/ — standar ASD-STE100 Simplified Technical English dan kamus resmi (unduhan gratis).
- https://en.wikipedia.org/wiki/Simplified_Technical_English — ringkasan aturan 20/25 kata, technical names, dan asal standar.
- https://en.wikipedia.org/wiki/Readability — kenapa kalimat pendek dan satu instruksi per kalimat menurunkan beban baca.
