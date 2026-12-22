---
name: crosspost
description: 'Use when crossposting one idea to X, LinkedIn, Threads.'
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# crosspost

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/crosspost/SKILL.md` (sumber asli).

# Crosspost

Distribute content across platforms without turning it into the same fake post in four costumes.

## When to Use

- Pengguna ingin menerbitkan **satu ide yang sama** ke beberapa platform (X, LinkedIn, Threads, Bluesky) dengan versi yang cocok per platform.
- Ada launch, update, rilis, atau esai yang perlu dipecah jadi beberapa varian, bukan satu blok copy-paste.
- Pengguna menyebut "crosspost", "post this everywhere", "adapt this for X and LinkedIn", "thread ke LinkedIn".
- Pengguna minta versi platform lain dari thread/tulisan yang sudah ada tanpa kehilangan suara penulis.
- Bukan untuk: riset/hasil tanpa konten matang (pakai `content-engine` atau `deep-research`), publish ke X saja lewat API (pakai `xurl`), atau platform di luar cakupan (Instagram/Threads media pertama pakai skill platform masing-masing).

## Core Rules

1. Do not publish identical copy across platforms.
2. Preserve the author's voice across platforms.
3. Adapt for constraints, not stereotypes.
4. One post should still be about one thing.
5. Do not invent a CTA, question, or moral if the source did not earn one.

## Workflow

### Step 1: Start with the Primary Version

Pick the strongest source version first:
- the original X post
- the original article
- the launch note
- the thread
- the memo or changelog

Use `content-engine` first if the source still needs voice shaping.

### Step 2: Capture the Voice Fingerprint

Run `brand-voice` first if the source voice is not already captured in the current session.

Reuse the resulting `VOICE PROFILE` directly.
Do not build a second ad hoc voice checklist here unless the user explicitly wants a fresh override for this campaign.

### Step 3: Adapt by Platform Constraint

### X

- keep it compressed
- lead with the sharpest claim or artifact
- use a thread only when a single post would collapse the argument
- avoid hashtags and generic filler

### LinkedIn

- add only the context needed for people outside the niche
- do not turn it into a fake founder-reflection post
- do not add a closing question just because it is LinkedIn
- do not force a polished "professional tone" if the author is naturally sharper

### Threads

- keep it readable and direct
- do not write fake hyper-casual creator copy
- do not paste the LinkedIn version and shorten it

### Bluesky

- keep it concise
- preserve the author's cadence
- do not rely on hashtags or feed-gaming language

## Posting Order

Default:
1. post the strongest native version first
2. adapt for the secondary platforms
3. stagger timing only if the user wants sequencing help

Do not add cross-platform references unless useful. Most of the time, the post should stand on its own.

## Banned Patterns

Delete and rewrite any of these:
- "Excited to share"
- "Here's what I learned"
- "What do you think?"
- "link in bio" unless that is literally true
- generic "professional takeaway" paragraphs that were not in the source

## Output Format

Return:
- the primary platform version
- adapted variants for each requested platform
- a short note on what changed and why
- any publishing constraint the user still needs to resolve

## Quality Gate

Before delivering:
- each version reads like the same author under different constraints
- no platform version feels padded or sanitized
- no copy is duplicated verbatim across platforms
- any extra context added for LinkedIn or newsletter use is actually necessary

## Related Skills

- `brand-voice` for reusable source-derived voice capture
- `content-engine` for voice capture and source shaping
- `x-api` / `xurl` for X publishing workflows

## Alur kerja

1. Kunci sumber terkuat (post/artikel/thread/changelog); tulis satu kalimat ide inti.
2. Ambil atau buat `VOICE PROFILE` (`brand-voice`); catat 3–5 ciri konkret: panjang kalimat, diksi, tingkat langsung, kebiasaan tanda baca.
3. Adaptasi per platform sesuai batasnya, **bukan** stereotip platform.
4. Periksa tiap varian terhadap quality gate: tidak identik, tidak bantalan, tidak bersih-bersih gaya.
5. Terbitkan: bentuk native terkuat dulu, lalu varian sekunder; jangan repost serentak bila urutan penting.
6. Laporkan perubahan + batasan publish yang belum selesai.

## Perintah nyata

```bash
# 1) Cek panjang & kata tiap varian sebelum publish (jangan asal kirim)
for f in x.md linkedin.md threads.md bsky.md; do
  printf '%-12s %4s kata  %5s karakter\n' "$f" "$(wc -w < "$f")" "$(wc -m < "$f")"
done

# 2) Pastikan tidak ada copy identik antar platform
sort -u x.md linkedin.md threads.md bsky.md | wc -l   # harus > jumlah baris terpanjang, bukan 1 file saja
# atau bandingkan per file:
cmp -s x.md linkedin.md && echo "IDENTIK — rewrite" || echo "beda — oke"

# 3) Terbitkan ke X bila diminta (xurl CLI)
xurl -X POST /2/tweets -d '{"text":"<isi post X>"}'

# 4) Simpan draft per platform supaya bisa direview sebelum publish
mkdir -p drafts && printf '%s\n' "<versi LinkedIn>" > drafts/linkedin.md
```

Untuk LinkedIn/Threads/Bluesky, terbitkan lewat UI/API resmi masing-masing; skill ini menghasilkan varian final, bukan bot publish. Verifikasi hasil terbit dengan membuka post URL dan membandingkan teks yang tampil.

## Jebakan

- Jangan menyalin versi LinkedIn ke Threads lalu memotongnya; itu menghasilkan copy "creator palsu".
- Jangan menambah pertanyaan penutup di LinkedIn hanya karena "LinkedIn begitu".
- Jangan memakai hashtag di X/Bluesky; feed-gaming language merusak suara.
- Jangan menambah CTA/moral yang tidak ada di sumber.
- Jangan menerbitkan varian sebelum quality gate; satu kalimat "excited to share" cukup untuk membatalkan.

## Verifikasi

- Bandingkan dua varian dengan `cmp -s`; harus berbeda.
- Hitung kata/karakter ulang setelah edit; hasil harus stabil 2×.
- Baca keras satu varian: itu suara penulis yang sama, bukan "tone profesional" generik.

## Sumber

- https://github.com/affaan-m/ECC — repo asal ECC; skill `crosspost` ada di `.agents/skills/crosspost/SKILL.md`.
- https://raw.githubusercontent.com/affaan-m/ECC/main/.agents/skills/crosspost/SKILL.md — teks sumber asli.
- https://learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/posts-api — API share LinkedIn.
- https://docs.bsky.app/docs/api/com.atproto.repo.createRecord — endpoint publish Bluesky.
