---
name: brand-voice
description: "Use when building a reusable brand voice profile."
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# brand-voice

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/brand-voice/SKILL.md` (sumber asli).

# Brand Voice

Build a durable voice profile from real source material, then use that profile everywhere instead of re-deriving style from scratch or defaulting to generic AI copy.

## When to Activate

- the user wants content or outreach in a specific voice
- writing for X, LinkedIn, email, launch posts, threads, or product updates
- adapting a known author's tone across channels
- the existing content lane needs a reusable style system instead of one-off mimicry

## Source Priority

Use the strongest real source set available, in this order:

1. recent original X posts and threads
2. articles, essays, memos, launch notes, or newsletters
3. real outbound emails or DMs that worked
4. product docs, changelogs, README framing, and site copy

Do not use generic platform exemplars as source material.

## Collection Workflow

1. Gather 5 to 20 representative samples when available.
2. Prefer recent material over old material unless the user says the older writing is more canonical.
3. Separate "public launch voice" from "private working voice" if the source set clearly splits.
4. If live X access is available, use `x-api` to pull recent original posts before drafting.
5. If site copy matters, include the current ECC landing page and repo/plugin framing.

## What to Extract

- rhythm and sentence length
- compression vs explanation
- capitalization norms
- parenthetical use
- question frequency and purpose
- how sharply claims are made
- how often numbers, mechanisms, or receipts show up
- how transitions work
- what the author never does

## Output Contract

Produce a reusable `VOICE PROFILE` block that downstream skills can consume directly. Use the schema in [references/voice-profile-schema.md](references/voice-profile-schema.md).

Keep the profile structured and short enough to reuse in session context. The point is not literary criticism. The point is operational reuse.

## Affaan / ECC Defaults

If the user wants Affaan / ECC voice and live sources are thin, start here unless newer source material overrides it:

- direct, compressed, concrete
- specifics, mechanisms, receipts, and numbers beat adjectives
- parentheticals are for qualification, narrowing, or over-clarification
- capitalization is conventional unless there is a real reason to break it
- questions are rare and should not be used as bait
- tone can be sharp, blunt, skeptical, or dry
- transitions should feel earned, not smoothed over

## Hard Bans

Delete and rewrite any of these:

- fake curiosity hooks
- "not X, just Y"
- "no fluff"
- forced lowercase
- LinkedIn thought-leader cadence
- bait questions
- "Excited to share"
- generic founder-journey filler
- corny parentheticals

## Persistence Rules

- Reuse the latest confirmed `VOICE PROFILE` across related tasks in the same session.
- If the user asks for a durable artifact, save the profile in the requested workspace location or memory surface.
- Do not create repo-tracked files that store personal voice fingerprints unless the user explicitly asks for that.

## Downstream Use

Use this skill before or inside:

- `content-engine`
- `crosspost`
- `lead-intelligence`
- article or launch writing
- cold or warm outbound across X, LinkedIn, and email

If another skill already has a partial voice capture section, this skill is the canonical source of truth.

## When to Use

- "Tulis dengan suara saya" / "ini tidak terdengar seperti saya" — butuh profil suara yang dipakai ulang.
- Menulis X thread, LinkedIn post, email dingin, atau launch note yang harus konsisten dengan penulis tertentu.
- Copy yang ada terasa generik AI; perlu aturan "yang tidak pernah dilakukan penulis" sebelum menulis ulang.

Bukan untuk: riset audiens/pasar (`market-research`), kalender dan distribusi (`social-media-content-calendar`), atau menyusun naskah panjang dari nol (`article-writing`). Skill ini menghasilkan profil suara, bukan konten jadi.

## Perintah

Ukur sampel nyata (5–20 tulisan) sebelum menulis profil; angka ini jadi bukti, bukan kesan:

```bash
cat > samples.txt <<'EOF'
<paste 5-20 tulisan asli, satu paragraf per baris>
EOF
python3 - <<'PY'
import re, statistics
t = open("samples.txt").read()
sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]
lens = [len(s.split()) for s in sents]
print("kalimat:", len(sents), "| rata2 kata:", round(statistics.mean(lens), 1),
      "| median:", statistics.median(lens), "| p90:", sorted(lens)[int(len(lens)*0.9)-1])
print("pertanyaan:", t.count("?"), "| tanda kurung:", t.count("("), "| huruf besar di tengah:", len(re.findall(r"(?<=[a-z])[A-Z]", t)))
PY
```

Cek frasa terlarang muncul di draf (harus kosong):

```bash
grep -nEi "excited to share|no fluff|not just|game.?changer|thought leader" draf.md 2>/dev/null || echo "bersih"
```

## Jebakan

- Sampel < 5 tulisan → "pola" sebenarnya kebetulan; minta tambahan atau turunkan keyakinan.
- Mencampur launch voice publik dan voice kerja privat dalam satu profil → aturan saling bertabrakan.
- Profil jadi esai kritik sastra; yang dipakai hanya blok ringkas yang bisa ditempel ke konteks.
- Menggunakan contoh generik platform ("LinkedIn thought-leader") sebagai sumber; itu bukan suara penulis.
- Semua "hard bans" dihapus saat menulis ulang sehingga kalimat generik kembali.
- Menyimpan sidik jari suara pribadi ke berkas repo tanpa diminta.

## Verifikasi

- Hitungan sampel tercatat (jumlah tulisan, rata-rata panjang kalimat, frekuensi pertanyaan).
- Ulangi skrip pada sampel yang sengaja dicampur dua penulis → sebaran panjang melebar; profil harus menolak, bukan dipaksa.
- `grep` frasa terlarang pada draf kosong.
- Profil `VOICE PROFILE` bisa dipakai di tugas berikutnya tanpa membuka sampel lagi.

## Rujukan

- `references/voice-profile-schema.md` — skema blok `VOICE PROFILE`.
- Sumber asli: `affaan-m/ECC` — `.agents/skills/brand-voice/SKILL.md`.

## Sumber

- https://github.com/affaan-m/ECC — skill asal dan konteks ECC.
- https://www.nngroup.com/articles/tone-of-voice-dimensions/ — empat dimensi tone (formal, serius, hormat, antusias).
- https://developers.google.com/style/tone — panduan voice/tone yang bisa dioperasionalkan.
