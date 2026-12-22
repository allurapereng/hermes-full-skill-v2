---
name: songwriting-and-ai-music
description: 'Use when songwriting craft and Suno AI music prompts.'
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [songwriting, suno, lirik, prompt, music, parody]
triggers:
  - "menulis atau memperbaiki lirik lagu (struktur, rima, meter, hook)"
  - "menyusun prompt gaya Suno AI dan metatag performa"
  - "membuat parody atau adaptasi lirik dari lagu yang sudah ada"
  - "memperbaiki pelafalan kata sulit untuk penyanyi AI"
metadata:
  hermes:
    category: creative
---

# Songwriting & AI Music Generation

## When to Use
Songwriting craft and Suno AI music prompts.

Everything here is a GUIDELINE, not a rule. Art breaks rules on purpose.
Use what serves the song. Ignore what doesn't.

- Menulis lirik lagu baru atau memperbaiki struktur, rima, dan meter.
- Menyusun prompt gaya Suno dan metatag performa (termasuk arah dinamika).
- Membuat parody/adaptasi dari lagu yang sudah ada.
- Bukan untuk: produksi audio/mastering lokal (`audio-dsp-production`), podcast atau voice-over (`tts`, `generate-podcast`), atau video musik motion (`video-motion-arsenal`).

## Alur kerja

1. **Kunci konsep/hook** — apa inti emosionalnya? Tulis satu kalimat sebelum baris apa pun.
2. **Kalau adaptasi**, petakan struktur asli (suku kata, rima, stres) di `references/5-parody-and-adaptation.md`.
3. **Generate bahan mentah** bebas sebelum dikunci ke struktur.
4. **Draf lirik ke struktur** yang dipilih (lihat `references/1-song-structure...`).
5. **Baca/baca nyaring** — tangkap tersendat, perbaiki meter; pindahkan kata satu suku kata untuk menjaga ritme.
6. **Bangun style description Suno** — jelaskan perjalanan dinamis (whisper→roar), bukan sekadar daftar genre.
7. **Tambah metatag** di lirik untuk arah performa.
8. **Generate 3–5 variasi minimum**, perlakukan seperti take rekaman.
9. **Pilih terbaik**, pakai Extend/Continue; restate genre/mood saat extend agar gaya tidak hanyut.
10. **Simpan yang berhasil** beserta prompt/struktur agar bisa diulang.

## 3. Emotional Arc and Dynamics

Think of a song as a journey, not a flat road.

ENERGY MAPPING (rough idea, not prescription):
  Intro: 2-3  |  Verse: 5-6  |  Pre-Chorus: 7
  Chorus: 8-9  |  Bridge: varies  |  Final Chorus: 9-10

The most powerful dynamic trick: CONTRAST.
- Whisper before a scream hits harder than just screaming
- Sparse before dense. Slow before fast. Low before high.
- The drop only works because of the buildup
- Silence is an instrument

"Whisper to roar to whisper" — start intimate, build to full power,
strip back to vulnerability. Works for ballads, epics, anthems.

## 7. Phonetic Tricks for AI Singers

AI vocalists don't read — they pronounce. Help them:

PHONETIC RESPELLING:
- Spell words as they SOUND: "through" -> "thru"
- Proper nouns are highest failure rate — test early
- "Nous" -> "Noose" (forces correct pronunciation)
- Hyphenate to guide syllables: "Re-search", "bio-engineering"

DELIVERY CONTROL:
- ALL CAPS = louder, more intense
- Vowel extension: "lo-o-o-ove" = sustained/melisma
- Ellipses: "I... need... you" = dramatic pauses
- Hyphenated stretch: "ne-e-ed" = emotional stretch

ALWAYS:
- Spell out numbers: "24/7" -> "twenty four seven"
- Space acronyms: "AI" -> "A I" or "A-I"
- Test proper nouns/unusual words in a short 30-second clip first
- Once generated, pronunciation is baked in — fix in lyrics BEFORE

## 8. Workflow

1. Write the concept/hook first — what's the emotional core?
2. If adapting, map the original structure (syllables, rhyme, stress)
3. Generate raw material — brainstorm freely before structuring
4. Draft lyrics into the structure
5. Read/sing aloud — catch stumbles, fix meter
6. Build the Suno style description — paint the dynamic journey
7. Add metatags to lyrics for performance direction
8. Generate 3-5 variations minimum — treat them like recording takes
9. Pick the best, use Extend/Continue to build on promising sections
10. If something great happens by accident, keep it

EXPECT: ~3-5 generations per 1 good result. Revision is normal.
Style can drift in extensions — restate genre/mood when extending.

## 9. Lessons Learned

- Describing the dynamic ARC in the style field matters way more
  than just listing genres. "Whisper to roar to whisper" gives
  Suno a performance map.
- Keeping some original lines intact in a parody adds recognizability
  and emotional weight — the audience feels the ghost of the original.
- The bridge slot in a song is where you can transform imagery.
  Swap the original's specific references for your theme's metaphors
  while keeping the emotional function (reflection, shift, revelation).
- Monosyllabic word swaps in hooks/tags are the cleanest way to
  maintain rhythm while changing meaning.
- A strong vocal persona description in the style field makes a
  bigger difference than any single metatag.
- Don't be precious about rules. If a line breaks meter but hits
  harder, keep it. The feeling is what matters. Craft serves art,
  not the other way around.

## 10. Local / Open-Source Music Generation

For local, GPU-based generation instead of Suno, two optional skills
cover this (heavy dependencies, so not installed by default):

- **heartmula** — full songs with vocals from lyrics + tags
  (open-source Suno alternative, 8-16GB VRAM):
  `hermes skills install official/creative/heartmula`
- **audiocraft** — Meta's MusicGen (instrumental text-to-music) and
  AudioGen (sound effects):
  `hermes skills install official/creative/audiocraft-audio-generation`

The lyric-writing and prompting craft in this skill applies to
heartmula too — its input format is lyrics with bracketed structure
tags plus comma-separated style tags.

## Perintah nyata

```sh
# Pasang jalur lokal (opsional) lalu cek GPU sebelum menjanjikan render
hermes skills install official/creative/heartmula
hermes skills install official/creative/audiocraft-audio-generation
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python3 -c "import torch; print('cuda', torch.cuda.is_available(), torch.cuda.device_count())"

# Baca referensi yang relevan sebelum menulis
ls references/
```

```sh
# Hitung suku kata kasar per baris untuk mengecek meter (vokal dianggap 1)
python3 - <<'PY'
import re
for line in ["Whisper to roar to whisper", "Re-search the bio-engineering"]:
    print(len(re.findall(r"[aeiouy]+", line.lower(), re.I)), line)
PY
```

## Jebakan

- Pelafalan terkunci setelah generate; perbaiki ejaan fonetik di lirik sebelum render, bukan sesudah.
- Extend bisa menggeser genre/mood; restate genre dan mood di setiap extend.
- Nama diri/kata tak umum adalah kegagalan terlazim — uji di klip 30 detik dulu.
- `24/7`, `AI` tertulis angka/singkatan akan salah diucapkan; tulis "twenty four seven", "A I".
- Angka energi di atas panduan, bukan resep; "whisper to roar to whisper" adalah peta performa.
- Mengganti baris asli di parody menurunkan pengenalan; pertahankan beberapa baris kunci.
- Harapan realistis: ~3–5 generasi per 1 hasil bagus; jangan berhenti di take pertama.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Cek satu baris lirik dibaca nyaring: tidak ada kata yang jatuh di luar ketukan yang dimaksud.

## Detail references
- `references/6-suno-ai-prompt-engineering.md` — 6. Suno AI Prompt Engineering

## Rujukan lanjutan

- `references/5-parody-and-adaptation.md`
- `references/4-writing-lyrics-that-work.md`
- `references/2-rhyme-meter-and-sound.md`
- `references/1-song-structure-pick-one-or-invent-your-own.md`

## Sumber

- https://suno.com/
- https://help.suno.com/
- https://suno.com/blog
- https://github.com/facebookresearch/audiocraft
