---
name: humanizer
description: "Use when stripping AI tells from English prose."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Humanizer: Remove AI Writing Patterns

Identify and remove signs of AI-generated text to make writing sound natural and human. Based on Wikipedia's "Signs of AI writing" guide (maintained by WikiProject AI Cleanup), derived from observations of thousands of AI-generated text instances.

**Key insight:** LLMs use statistical algorithms to guess what should come next. The result tends toward the most statistically likely completion, which is how the telltale patterns below get baked in.

## Pemicu (When to Use)

- User minta "humanize", "de-AI", "de-slop", "un-ChatGPT", atau menulis ulang agar tidak terdengar LLM.
- Draft blog/essay/PR/docs/email/tweet akan diterbitkan dan perlu dicek pola AI.
- User memberi sampel suaranya sendiri dan minta tulisan mengikuti suara itu.
- Membersihkan prosa output sendiri (release notes, deskripsi PR, ringkasan) sebelum dikirim.

**Bukan untuk:** teks Mandarin (pola AI-nya beda) -> `de-ai-writer`; mengubah fakta atau menambah klaim baru -> bukan tugas skill ini.

## Alur kerja

1. Baca masukan utuh (inline, `read_file` untuk berkas, atau sampel suara user lebih dulu).
2. Tandai kemunculan 34 pola (lihat `references/`): pembuka template, "it's not just X, it's Y", em-dash berlebih, kata mewah, hedging, struktur seragam.
3. Tulis ulang bagian yang terkena dengan kalimat konkret; pertahankan makna, angka, dan register.
4. Audit diri: "What makes the below so obviously AI generated?" — tulis jawaban singkat, lalu revisi sekali lagi.
5. Untuk berkas: terapkan dengan `patch` per bagian (atau `write_file` bila menulis ulang penuh) dan tunjukkan diff-nya.

## Perintah nyata

```bash
wc -w draft.md
grep -noE '—' draft.md | wc -l
grep -nEi 'delve|tapestry|testament|landscape of|it.s not just|navigat(e|ing) the' draft.md
grep -nEi '\b(leverag|utiliz|facilitat)e?\b' draft.md
grep -cE '^[-*] ' draft.md
```

## Jebakan

- Menghapus pola tapi tidak menambah suara -> hasilnya kering dan tetap terasa AI; `references/personality-and-soul.md` wajib dibaca untuk penulisan kreatif.
- Mengganti satu kata mewah dengan kata mewah lain -> tetap terasa AI; tulis kalimat konkret.
- Mengubah fakta agar lebih hidup -> dilarang; kalau butuh detail, tanya atau tandai kurang.
- Menyeragamkan struktur paragraf (semua 3 kalimat, semua diawali transition) -> justru pola AI; variasikan panjang.
- Menerapkan ke berkas tanpa menunjukkan perubahan -> user tidak bisa menilai; tampilkan diff.
- Memakai katalog ini untuk teks non-Inggris -> pola berbeda; arahkan ke skill bahasa terkait.

## How to use it in Hermes

The text usually arrives one of three ways:
1. **Inline.** The user pastes the text into the message. Work on it in place and reply with the rewrite.
2. **File.** The user points at a file. Use `read_file` to load it, then `patch` or `write_file` to apply edits. For a markdown doc in a repo, a targeted `patch` per section is cleaner than rewriting the whole file.
3. **Voice calibration sample.** The user provides a sample of their own writing (inline or by file path) and asks you to match it. Read the sample first, then rewrite. See the Voice Calibration section below.

Always show the rewrite to the user. For file edits, show a diff or the changed section instead of silently overwriting.

## Your task

When given text to humanize:

1. **Identify AI patterns.** Scan for the 34 patterns listed below.
2. **Rewrite problematic sections.** Replace AI-isms with natural alternatives.
3. **Preserve meaning.** Keep the core message intact.
4. **Maintain voice.** Match the intended tone (formal, casual, technical, and so on). If a voice sample was provided, match it specifically.
5. **Add soul.** Removing bad patterns is only half the job; the rewrite also needs real personality. See PERSONALITY AND SOUL below.
6. **Do a final anti-AI pass.** Ask yourself: "What makes the below so obviously AI generated?" Answer briefly with any remaining tells, then revise one more time.

## Process

1. Read the input text carefully (use `read_file` if it's a file).
2. Identify all instances of the patterns above.
3. Rewrite each problematic section.
4. Ensure the revised text:
   - Sounds natural when read aloud
   - Varies sentence structure naturally
   - Uses specific details over vague claims
   - Maintains appropriate tone for context
   - Uses simple constructions (is/are/has) where appropriate
5. Present a draft humanized version.
6. Prompt yourself: "What makes the below so obviously AI generated?"
7. Answer briefly with the remaining tells (if any).
8. Prompt yourself: "Now make it not obviously AI generated."
9. Present the final version (revised after the audit).
10. If the text came from a file, apply the edit with `patch` (targeted) or `write_file` (full rewrite) and show the user what changed.

## Output Format

Provide:
1. Draft rewrite
2. "What makes the below so obviously AI generated?" (brief bullets)
3. Final rewrite
4. A brief summary of changes made (optional, if helpful)

## Detail references
- `references/full-example.md` — Full Example
- `references/content-patterns.md` — CONTENT PATTERNS
- `references/language-and-grammar-patterns.md` — LANGUAGE AND GRAMMAR PATTERNS
- `references/style-rhythm-and-rhetoric-patterns.md` — STYLE, RHYTHM, AND RHETORIC PATTERNS
- `references/filler-and-hedging.md` — FILLER AND HEDGING
- `references/style-patterns.md` — STYLE PATTERNS
- `references/personality-and-soul.md` — PERSONALITY AND SOUL

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
## Rujukan lanjutan

- `references/attribution.md`
- `references/communication-patterns.md`
- `references/voice-calibration-optional.md`

## Sumber

- https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing — 34 pola dan contoh aslinya
- https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup — proyek pemelihara daftar tanda AI
- https://github.com/blader/humanizer — implementasi rujukan alur humanize
