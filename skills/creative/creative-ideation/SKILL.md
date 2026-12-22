---
name: creative-ideation
description: 'Use when generating ideas with named ideation methods.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [ideation, creativity, triz, scamper, constraints]
triggers:
  - "open-ended: mau bikin apa, stuck, inspire me"
  - "minta ide lebih aneh atau bantu memilih"
  - "butuh research question atau constraint library"
dependencies:
  - "references/full-prompt-library.md dan references/methods/ lokal"
  - "tidak butuh API eksternal"
metadata:
  hermes:
    category: creative
---

# Creative Ideation

A library of ideation methods for any domain. Read the user's situation, route to the matching method, apply, generate output that is specific and non-obvious. Methods are tools — pick the right one for the situation, don't perform all of them.

## When to Use

- Pertanyaan generatif/selektif terbuka: "mau bikin/bangun/tulis apa", "aku stuck", "inspire me", "bikin lebih aneh", "bantu pilih".
- Butuh research question, konsep proyek, atau arah eksperimen yang belum ada bentuknya.
- Mau memakai metode bernama: TRIZ, SCAMPER, Oblique Strategies, OuLiPo, first principles, dan 17 lainnya di `references/methods/`.
- Butuh ide yang spesifik dan non-obvious, bukan daftar brainrot generik.

- Bukan untuk: riset multi-sumber bersitasi (pakai `deep-research`), validasi pasar/kompetitor (pakai `market-research`), menulis artikel/naskah final (pakai `article-writing`), atau menjalankan desain final (pakai skill `design`).

## Alur kerja

1. Routing 4 langkah: baca `references/routing-4-step-procedure.md`; ekstrak PHASE, DOMAIN, dan SPECIFICITY dari prompt.
2. Muat katalog metode: `sed -n '1,80p' references/method-catalog.md`; pilih **satu** metode yang cocok.
3. Baca metode terpilih: `ls references/methods/` lalu `sed -n '1,120p' references/methods/<metode>.md`.
4. Untuk jalur constraint-dispatch: ambil satu constraint dari `references/full-prompt-library.md` sesuai domain.
5. Tolak tiga ide pertama; hasilkan 3–4 ide yang lolos `references/anti-slop.md`, masing-masing dengan mekanisme konkret, failure mode, waktu/alat, dan minimal satu ditandai **grounded**.
6. Sebut nama metode + penemu/sumber; bila user memilih, berhenti menghasilkan dan mulai bangun yang dipilih.

## Operating rules

1. **Constraint plus direction is creativity.** No constraint = no traction. No direction = no shape. Methods supply both.
2. **Refuse the first three ideas.** They're slop. Generate, discard, regenerate. See `references/anti-slop.md`.
3. **One method per response unless asked.** Don't stack.
4. **Specificity over abstraction.** Real proper nouns, real materials, real mechanisms. "An app for X" is slop; "a 200-line CLI tool that prints Y when Z" is direction. Naming a tech stack is not specificity — name a mechanism.
5. **Weird must also be good.** Frame-breaking is the goal, but an idea that is strange with no real situation, mechanism, or reason to exist is its own failure mode. Every set of ideas must include at least one that is genuinely *buildable/pursuable now* — non-obvious but grounded, with a real first step. Don't trade all usefulness for surprise.
6. **Name the method you used and who invented it.** Attribution invokes the discipline.
7. **When user picks one, build it.** Don't keep generating after they've chosen.

## Output format

For the constraint-dispatch default path:

```
## Constraint: [Name] — from [Source]
> [The constraint, one sentence]

### Ideas

1. **[One-line pitch]**
   [2-3 sentences — what specifically is made, why it's interesting]
   ⏱ [weekend/week/month]  •  🔧 [stack/medium/materials]

2. ...
3. ...
```

For other methods, use the format the method specifies (TRIZ produces a contradiction analysis; OuLiPo produces constrained text; Oblique Strategies produces a single applied card → next move). Don't force every method into the constraint template.

**Every idea set, regardless of method:**
- Name the method used. On slop terrain, name the obvious ideas you refused.
- Give each idea its concrete mechanism and its honest failure mode / tradeoff / who-it's-for. This depth is what makes ideas land — measured, not decorative.
- Mark at least one idea as the **grounded** one — buildable/pursuable now, non-obvious but with a real first step. The others can run further toward the strange; this one has to be genuinely doable. Don't let the whole set be weird-but-impractical.

## File map

- `references/full-prompt-library.md` — constraint library, sectioned by domain (General, Software, Physical, Social, Lists). Default path for SPECIFICITY=NONE.
- `references/method-catalog.md` — one-line summary + when-to-use per method
- `references/heuristics.md` — extended decision tree for edge cases
- `references/anti-slop.md` — anti-slop rules; apply to every output
- `references/exercises.md` — time-boxed exercises (5min / 30min / 1hr / day / week)
- `references/methods/` — 22 named methods, one file each, load only the one you're using

## Attribution

Constraint-dispatch core adapted from [wttdotm.com/prompts.html](https://wttdotm.com/prompts.html). Methods drawn from primary sources cited in each method file.

## Jebakan

- Satu metode per respons kecuali diminta; menumpuk metode mengaburkan attribution.
- "Aplikasi untuk X" adalah slop; sebut mekanisme nyata, material, atau batasan teknis.
- Semua ide weird tapi tak bisa dikerjakan = gagal; minimal satu harus grounded dan punya langkah pertama.
- Jangan terus menghasilkan setelah user memilih; itu membuang waktu dan mengaburkan keputusan.
- Jangan mengarang nama metode atau penemu; ambil dari file metode.
- Jangan menge-numerasi semua constraint di library; pilih satu.
- Weird tanpa situasi/alasan adalah failure mode tersendiri.
- Nama tech stack bukan specificity; specificity = mekanisme.
- Mode SELECTING butuh kriteria dan trade-off, bukan lebih banyak ide.

## Verifikasi
- Pastikan output menyebut metode + sumber, dan tiap ide punya mekanisme serta failure mode.
- Cek minimal satu ide bertanda grounded (bisa dimulai sekarang).
- Uji prompt "make it weirder": routing harus masuk fase SUBVERTING, bukan GENERATING.
- Uji prompt "bantu pilih": harus membandingkan opsi, bukan menambah daftar ide.
- Baca ulang terhadap `references/anti-slop.md`; buang ide yang hanya abstraksi.

## Sumber
- https://wttdotm.com/prompts.html
- https://en.wikipedia.org/wiki/TRIZ
- https://en.wikipedia.org/wiki/Oblique_Strategies
- https://en.wikipedia.org/wiki/SCAMPER

## Detail references
- `references/routing-4-step-procedure.md` — Routing 4 langkah
- `references/method-catalog.md` — katalog 22 metode
- `references/methods/` — satu file per metode
