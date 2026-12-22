---
name: content-engine
description: "Use when drafting platform-native content from source."
vendor: impor-ecc
version: 1.1.0
author: hermes
license: MIT
tags:
  - content
  - x
  - linkedin
  - repurposing
triggers:
  - tulis post/thread X atau LinkedIn dari materi sumber
  - repurpose artikel, podcast, demo, atau catatan internal
  - susun kampanye peluncuran dan urutan posting
dependencies:
  - brand-voice
  - crosspost
  - x-api
metadata:
  hermes:
    category: agent
---

# content-engine

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/content-engine/SKILL.md` (sumber asli).

# Content Engine

Build platform-native content without flattening the author's real voice into platform slop.

## When to Activate

- writing X posts or threads
- drafting LinkedIn posts or launch updates
- scripting short-form video or YouTube explainers
- repurposing articles, podcasts, demos, docs, or internal notes into public content
- building a launch sequence or ongoing content system around a product, insight, or narrative

## Non-Negotiables

1. Start from source material, not generic post formulas.
2. Adapt the format for the platform, not the persona.
3. One post should carry one actual claim.
4. Specificity beats adjectives.
5. No engagement bait unless the user explicitly asks for it.

## Source-First Workflow

Before drafting, identify the source set:
- published articles
- notes or internal memos
- product demos
- docs or changelogs
- transcripts
- screenshots
- prior posts from the same author

If the user wants a specific voice, build a voice profile from real examples before writing.
Use `brand-voice` as the canonical workflow when voice consistency matters across more than one output.

## Voice Handling

`brand-voice` is the canonical voice layer.

Run it first when:

- there are multiple downstream outputs
- the user explicitly cares about writing style
- the content is launch, outreach, or reputation-sensitive

Reuse the resulting `VOICE PROFILE` here instead of rebuilding a second voice model.
If the user wants Affaan / ECC voice specifically, still treat `brand-voice` as the source of truth and feed it the best live or source-derived material available.

## Hard Bans

Delete and rewrite any of these:
- "In today's rapidly evolving landscape"
- "game-changer", "revolutionary", "cutting-edge"
- "here's why this matters" unless it is followed immediately by something concrete
- ending with a LinkedIn-style question just to farm replies
- forced casualness on LinkedIn
- fake engagement padding that was not present in the source material

## Platform Adaptation Rules

### X

- open with the strongest claim, artifact, or tension
- keep the compression if the source voice is compressed
- if writing a thread, each post must advance the argument
- do not pad with context the audience does not need

### LinkedIn

- expand only enough for people outside the immediate niche to follow
- do not turn it into a fake lesson post unless the source material actually is reflective
- no corporate inspiration cadence
- no praise-stacking, no "journey" filler

### Short Video

- script around the visual sequence and proof points
- first seconds should show the result, problem, or punch
- do not write narration that sounds better on paper than on screen

### YouTube

- show the result or tension early
- organize by argument or progression, not filler sections
- use chaptering only when it helps clarity

### Newsletter

- open with the point, conflict, or artifact
- do not spend the first paragraph warming up
- every section needs to add something new

## Alur kerja

1. Kumpulkan sumber lebih dulu: artikel, catatan/memo, demo, docs/changelog, transkrip, screenshot, atau post lama penulis yang sama.
2. Bila voice konsisten penting untuk >1 output, jalankan `brand-voice` dan simpan `VOICE PROFILE`; jangan membangun model suara kedua.
3. Pilih aset jangkar.
4. Ekstrak 3-7 klaim atau adegan atomik.
5. Urutkan berdasarkan ketajaman, kebaruan, dan bukti.
6. Tetapkan satu ide kuat per output.
7. Adaptasi struktur per platform (X, LinkedIn, video pendek, YouTube, newsletter).
8. Buang filler khas platform; jalankan Quality Gate sebelum kirim.

```bash
ls source/ notes/ docs/
rg -n "claim|hasil|angka" notes/ | head -30
wc -w source/*.md
```

## Deliverables

When asked for a campaign, return:
- a short voice profile if voice matching matters
- the core angle
- platform-native drafts
- posting order only if it helps execution
- gaps that must be filled before publishing

## Quality Gate

Before delivering:
- every draft sounds like the intended author, not the platform stereotype
- every draft contains a real claim, proof point, or concrete observation
- no generic hype language remains
- no fake engagement bait remains
- no duplicated copy across platforms unless requested
- any CTA is earned and user-approved

## Related Skills

- `brand-voice` for source-derived voice profiles
- `crosspost` for platform-specific distribution
- `x-api` for sourcing recent posts and publishing approved X output

## When to Use

- "tulis thread X dari artikel ini" atau "ubah catatan ini jadi post LinkedIn".
- "bikin skrip video pendek dari demo produk" / "script YouTube explainer".
- "repurpose podcast/transcript jadi 5 post" atau "susun urutan peluncuran".
- "post ini terlalu generik, tulis ulang dengan suara penulis".

Bukan untuk: riset topik dari nol (pakai `deep-research`), distribusi/crosspost otomatis (pakai `crosspost`), atau publish langsung ke API (pakai `xurl`/`x-api`). Bukan juga untuk membuat klaim/produk yang belum ada bukti.

## Jebakan

- **Mulai dari formula generik** = slop; selalu mulai dari sumber dan klaim nyata.
- **Voice berbeda antar output** bila `brand-voice` tidak dijalankan lebih dulu.
- **Satu post banyak klaim** melemahkan; satu klaim kuat per output.
- **Adaptasi platform mengubah persona**, bukan format — jaga suara penulis.
- **Frasa terlarang** ("In today's rapidly evolving landscape", "game-changer", "revolutionary", "cutting-edge") harus dihapus, bukan dihaluskan.
- **Pertanyaan penutup LinkedIn** untuk memancing balasan = engagement bait; buang kecuali diminta.
- **Detail yang tidak ada di sumber** jangan ditambah; tandai gap.
- **Duplikasi copy lintas platform** hanya boleh bila diminta.

## Guardrail

- Jangan mengarang angka, kutipan, atau hasil yang tidak ada di sumber.
- Jangan menambah engagement bait atau CTA tanpa persetujuan user.
- Jangan publish atas nama user tanpa persetujuan output final.
- Jangan memakai ulang `VOICE PROFILE` di luar konteks yang diberikan.
- Jangan menghapus ketidakpastian sumber; sebut gap sebelum publish.

## Kriteria selesai

- [ ] Sumber/aset jangkar tercatat dan klaim bisa dilacak ke sumber.
- [ ] Voice profile dipakai bila >1 output atau user peduli gaya.
- [ ] Setiap draft punya satu klaim/bukti konkret.
- [ ] Tidak ada hard ban/hype atau engagement bait.
- [ ] Adaptasi platform sesuai aturan (X, LinkedIn, video, YouTube, newsletter).
- [ ] Gap yang harus diisi sebelum publish disebutkan.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Sumber

- `https://github.com/affaan-m/ECC` — repo sumber asal (`affaan-m/ECC`) untuk skill content-engine.
- `https://github.com/affaan-m/ECC/blob/main/.agents/skills/content-engine/SKILL.md` — berkas upstream verbatim.
- `https://developer.x.com/en/docs/x-api` — API X untuk mengambil post sumber/publish yang disetujui.
- `https://learn.microsoft.com/en-us/linkedin/marketing/` — API marketing LinkedIn untuk distribusi resmi.

## Rujukan
- Sumber: `affaan-m/ECC` — `.agents/skills/content-engine/SKILL.md`
