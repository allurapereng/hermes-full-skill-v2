---
name: competitive-platform-analysis
description: "Use when scoping which rivals to benchmark."
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# competitive-platform-analysis

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/competitive-platform-analysis/SKILL.md` (sumber asli).

# Competitive Platform Analysis

Use this skill to decide **who to benchmark** and **where to find them** before
any scoring begins. A competitive analysis is only as good as its frame: the
wrong set makes the client look either unbeatable or doomed. The goal is a
defensible, decision-relevant set — not an exhaustive census.

## Pemicu

- Mulai proyek benchmarking: perlu daftar kompetitor sebelum menilai.
- Ragu kandidat masuk Direct / Adjacent / Aspirational.
- Butuh scope yang bisa dipertahankan untuk laporan market landscape.
- Sudah ada positioning brief dan mau tahu siapa yang mengisi posisi itu.

**Bukan untuk:** memberi skor (`hx-benchmark-methodology`); merakit laporan (`hx-competitive-report-structure`); riset pasar skala luas (`market-research`).

## When to Activate

- About to start a competitive benchmarking project and need to define the competitor set first.
- Unsure which companies belong in Direct / Adjacent / Aspirational tiers.
- Need a defensible, pruned scope for a market landscape report.
- Has a positioning brief and wants to identify who contests that position.
- First step before running benchmark-methodology.

## Client positioning brief (establish first)

Before scoping the set, establish the client's positioning brief. If you don't
already have it, run a short brand-discovery interview to elicit it — do **not**
invent one and do **not** scope the set blind. The brief supplies:

- **Identity / aesthetic register** — what kind of studio or company this is and
  how it presents itself.
- **Offer** — what services or products it delivers.
- **Target clients** — who it sells to.
- **Differentiator** — the moat or positioning argument the client believes in.
- **Scoping consequence** — the implication for how to weight competitors (e.g.,
  prioritize by distinctiveness vs. capability overlap vs. price).
- **Strategic tension** — the paired axes that define the client's white-space
  (e.g., memorability × hireability).

**Do not proceed without the positioning brief.** A competitor list scoped
without the client's lens is noise, not intelligence. The scoping consequence in
particular determines which competitors are *strong* rivals (those that contest
the client's moat) vs. merely overlapping on service menu.

## Selection criteria

For each candidate, capture these axes — they decide both inclusion and tier:

- **Size / model** — solo, micro-studio (2–8), boutique (sub-30), mid-size
  agency. Match the client's own band; same-band studios are the realistic
  head-to-head set.
- **Niche / specialization** — how closely the candidate's focus overlaps with
  the client's offer. Tighter overlap = more direct.
- **Geography / market** — EU vs US vs global-remote; language; time-zone reach.
  Note whether they win the same clients the client targets.
- **Pricing & engagement model** — productized sprints, retainer, project,
  day-rate; transparent vs "contact us". Signals positioning maturity.
- **Portfolio style** — generic vs. opinionated/editorial vs. contrarian. Closer
  to the client's aesthetic register = more they contest the client's
  distinctiveness.
- **Technical depth / craft maturity** — relevant if the client's credibility
  story includes public process work, open tooling, or documented systems.
- **Brand strength** — does the studio have an ownable verbal/visual identity, or
  is it interchangeable? Weight this per the client's scoping consequence.

## Player taxonomy — axes to populate across

Don't sort competitors into niche-specific buckets; sort them along a few
generic axes so the landscape isn't skewed toward one archetype. These axes
apply to any creative-service market (design, motion, copywriting, branding,
content, film, etc.). Aim for breadth across each axis first, then prune to the
most instructive.

1. **Positioning stance** — *brand-led / editorial* (competes on identity,
   voice, POV) vs *capability-led* (competes on craft, throughput, outcomes).
   Populate both poles; the client's closest mirror sits at its own end.
2. **Specialization** — *specialist* (one tight discipline or vertical) vs
   *generalist* (broad service menu). Tighter overlap with the client's focus =
   more direct.
3. **Size / model** — *solo / micro* vs *boutique* vs *mid-size* vs
   *enterprise-scale*. Same-band players are the realistic head-to-head; larger
   bands are the aspirational/commercial-maturity reference.
4. **Engagement format** — *productized* (named sprints, audits, fixed packages)
   vs *bespoke* (custom project / retainer). Signals positioning maturity.
5. **Distinctiveness posture** — *conventional / safe* vs *contrarian /
   manifesto-driven*. The opinionated end is key for distinctiveness
   benchmarking in an editorial-category market.

## When to Use

- About to start a competitive benchmarking project and need to define the competitor set first.
- Unsure which companies belong in Direct / Adjacent / Aspirational tiers.
- Need a defensible, pruned scope for a market landscape report.
- Has a positioning brief and wants to identify who contests that position.
- First step before running benchmark-methodology.


## Alur kerja

1. Ambil positioning brief (identity register, offer, target clients, differensiator, scoping consequence, strategic tension); kalau belum ada, jalankan `hx-brand-discovery` — jangan dikarang.
2. Kumpulkan 15–25 kandidat dari beberapa sumber (pencarian, direktori, klien yang disebut, jejak sosial).
3. Nilai tiap kandidat pada 7 kriteria: size/model, niche, geography, pricing/engagement, portfolio style, technical depth, brand strength.
4. Petakan ke 5 sumbu taksonomi (stance, specialization, size, engagement, distinctiveness) untuk memastikan sebaran.
5. Pangkas ke 8–12 yang paling instruktif; beri tier Direct/Adjacent/Aspirational.
6. Tulis alasan inklusi/eksklusi per kandidat.
7. Serahkan set + alasan ke `hx-benchmark-methodology`.

## Perintah nyata

```bash
printf 'name,tier,size,niche,geo,pricing\n' > kandidat.csv
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('kandidat.csv')))
tier={'Direct':[],'Adjacent':[],'Aspirational':[]}
for r in rows: tier[r['tier']].append(r['name'])
for k,v in tier.items(): print(k, len(v), ', '.join(v))
PY
cut -d, -f2 kandidat.csv | sort | uniq -c
```

## Jebakan

- Jangan scope tanpa positioning brief — hasilnya noise.
- Jangan sortir ke bucket niche; pakai sumbu generik agar lanskap tidak condong.
- Daftar "top agencies" membawa bias ke yang paling banyak pemasaran; tambah sumber lain.
- Samakan band ukuran dengan klien; membandingkan solo vs enterprise-scale tanpa alasan = tidak defensible.
- Jangan campur aspirational ke direct.
- Exhaustive census bukan tujuan; prune berani.
- Pricing "contact us" adalah sinyal positioning — catat, jangan diabaikan.
- Mirip menu layanan tapi beda moat bukan rival kuat.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `affaan-m/ECC` — `.agents/skills/competitive-platform-analysis/SKILL.md`

## Sumber

- https://github.com/affaan-m/ECC — sumber asli skill (kriteria seleksi dan taksonomi)
- https://en.wikipedia.org/wiki/Competitor_analysis — kerangka dasar analisis kompetitor
- https://aprildunford.com/post/a-quickstart-guide-to-positioning — penentuan alternatif kompetitif
