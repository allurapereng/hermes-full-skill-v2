---
name: memento-flashcards
description: 'Use when scheduling flashcards with SM-2 or FSRS.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [flashcards, spaced-repetition, sm-2, fsrs, study]
triggers:
  - "user asks to remember a fact as a flashcard"
  - "user wants to review due cards"
  - "user wants a quiz from a YouTube video"
  - "import, export or inspect flashcard data"
dependencies: [youtube-content]
metadata:
  hermes:
    category: productivity
---

# Memento Flashcards — Spaced-Repetition Flashcard Skill

## When to use

Use this skill when the user wants to:

- **Remember a fact** — turn any statement into a Q/A flashcard
- **Study with spaced repetition** — review due cards and grade free-text answers
- **Quiz from a YouTube video** — fetch a transcript and generate a 5-question quiz
- **Manage decks** — organise cards into collections, export/import CSV
- Save facts as flashcards for later review, or inspect/delete flashcard data.

Bukan untuk: tanya-jawab umum, bantuan koding, atau tugas non-memori. Untuk merangkum video
tanpa kartu, pakai `youtube-content`.

## Overview

Memento gives you a local, file-based flashcard system with spaced-repetition scheduling.
Users can chat with their flashcards by answering in free text and having the agent grade the
response before scheduling the next review.

All card data lives in a single JSON file. No external API keys are required — you (the agent)
generate flashcard content and quiz questions directly.

User-facing response style for Memento Flashcards:

- Use plain text only. Do not use Markdown formatting in replies to the user.
- Keep review and quiz feedback brief and neutral. Avoid extra praise, pep, or long explanations.

## Quick Reference

| User intent | Action |
|---|---|
| "Remember that X" / "save this as a flashcard" | Generate a Q/A card, call `memento_cards.py add` |
| Sends a fact without mentioning flashcards | Ask "Want me to save this as a Memento flashcard?" — only create if confirmed |
| "Create a flashcard" | Ask for Q, A, collection; call `memento_cards.py add` |
| "Review my cards" | Call `memento_cards.py due`, present cards one-by-one |
| "Quiz me on [YouTube URL]" | Call `youtube_quiz.py fetch VIDEO_ID`, generate 5 questions, call `memento_cards.py add-quiz` |
| "Export my cards" | Call `memento_cards.py export --output PATH` |
| "Import cards from CSV" | Call `memento_cards.py import --file PATH --collection NAME` |
| "Show my stats" | Call `memento_cards.py stats` |
| "Delete a card" | Call `memento_cards.py delete --id ID` |
| "Delete a collection" | Call `memento_cards.py delete-collection --collection NAME` |

## Card Storage

Cards are stored in a JSON file at:

```
~/.hermes/skills/productivity/memento-flashcards/data/cards.json
```

**Never edit this file directly.** Always use `memento_cards.py` subcommands. The script handles
atomic writes (write to temp file, then rename) to prevent corruption.

The file is created automatically on first use.

## Penjadwalan: apa yang benar-benar dilakukan script

`memento_cards.py rate --id ID --rating easy|good|hard|retire` memakai interval tetap, bukan
kurva SM-2 penuh:

| Rating | Interval berikut | `ease_streak` | Efek |
|---|---|---|---|
| `hard` | +1 hari | reset 0 | review besok |
| `good` | +3 hari | reset 0 | review 3 hari |
| `easy` | +7 hari | +1 | 3× `easy` berturut-turut → `status: retired` |
| `retire` | 9999-12-31 (sentinel) | reset 0 | keluar dari `due` |

Agent boleh memberi `--user-answer` untuk menyimpan jawaban bebas user. Jawaban dinilai
sendiri oleh agent sebelum memanggil `rate`; jangan mengarang grade.

### Kalibrasi riset (kalau user minta interval lebih pintar)

- **SM-2** (SuperMemo, 1987): kartu baru diulang setelah **1 hari**, lalu **6 hari**, lalu
  `interval × EF`. EF mulai **2.5**; nilai 0–5 menaikkan (5), menahan (4), atau menurunkan EF;
  lantai **1.3**. Nilai <3 memulai ulang di 1 hari; nilai <4 diulang di hari yang sama.
- **FSRS** memodelkan peluang mengingat, bukan hanya interval tetap; tersedia di py-fsrs
  (`open-spaced-repetition/py-fsrs`) dengan `Rating` dan `Scheduler`.
- **Anki** memakai SM-2 termodifikasi + learning steps per preset (mis. `1m 10m`, `20m 2h`);
  preset mengikuti deck yang sedang dipelajari, bukan deck kartu saat ini.

Jangan mengklaim script memakai SM-2/FSRS: script memakai tabel di atas. Kalau user butuh
SM-2/FSRS sungguhan, hitung jadwal di luar lalu pilih `rate` terdekat atau tulis kartu baru.

## Langkah kerja

1. Tentukan apakah user minta simpan, review, kuis, atau kelola kartu.
2. Untuk review: `due`, tampilkan satu kartu, tunggu jawaban, nilai, lalu `rate` dengan rating yang cocok.
3. Untuk kuis YouTube: ekstrak video ID, `youtube_quiz.py fetch VIDEO_ID`, buat 5 pertanyaan, `add-quiz`.
4. Untuk impor/ekspor: gunakan subcommand, lalu ringkas hasilnya ke user.
5. Verifikasi dengan `stats` setelah perubahan besar.

## Pitfalls

- **Never edit `cards.json` directly** — always use the script subcommands to avoid corruption
- **Transcript failures** — some YouTube videos have no English transcript or have transcripts disabled; inform the user and suggest another video
- **Optional dependency** — `youtube_quiz.py` needs `youtube-transcript-api`; if missing, tell the user to run `pip install youtube-transcript-api`
- **Large imports** — CSV imports with thousands of rows work fine but the JSON output may be verbose; summarize the result for the user
- **Video ID extraction** — support both `youtube.com/watch?v=ID` and `youtu.be/ID` URL formats
- **`easy` tiga kali men-retire kartu** — jangan pakai `easy` sebagai rating default; itu mengeluarkan kartu dari antrean.
- **Grade tanpa jawaban user** — jangan menilai benar/salah sebelum user menjawab.

## Guardrail

- Jangan pernah membuat kartu dari fakta yang belum dikonfirmasi user (kecuali user eksplisit minta).
- Jangan menampilkan jawaban sebelum user mencoba menjawab.
- Jangan menghapus koleksi tanpa konfirmasi.

## Kriteria selesai

- [ ] Kartu tersimpan/terjadwal dan `stats` menunjukkan perubahan
- [ ] Feedback review singkat, polos, selalu menyebut jawaban benar
- [ ] Tidak ada edit langsung ke `cards.json`

## Verifikasi

Verify the helper scripts directly:

```bash
python3 ~/.hermes/skills/productivity/memento-flashcards/scripts/memento_cards.py stats
python3 ~/.hermes/skills/productivity/memento-flashcards/scripts/memento_cards.py add --question "Capital of France?" --answer "Paris" --collection "General"
python3 ~/.hermes/skills/productivity/memento-flashcards/scripts/memento_cards.py due
```

If you are testing from the repo checkout, run:

```bash
pytest tests/skills/test_memento_cards.py tests/skills/test_youtube_quiz.py -q
```

Agent-level verification:

- Start a review and confirm feedback is plain text, brief, and always includes the correct answer before the next card
- Run a YouTube quiz flow and confirm each answer receives visible feedback before the next question
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://spacedrepetition.info/algorithms/sm-2 — interval 1 hari, 6 hari, EF 2.5, lantai 1.3, aturan grade.
- https://docs.ankiweb.net/manual/deck-options — preset per deck, learning steps, contoh custom scheduling.
- https://github.com/open-spaced-repetition/py-fsrs — FSRS di Python (Rating, Scheduler).

## Detail references

- `references/procedure.md` — Procedure
