---
name: competitive-report-structure
description: "Use when assembling scored cards into a report."
vendor: impor-ecc
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# competitive-report-structure

> Ditulis ulang dari `affaan-m/ECC` :: `.agents/skills/competitive-report-structure/SKILL.md` (sumber asli).

# Competitive Report Structure

Use this skill to assemble scored competitor cards into a decision-grade report.
The report must answer three questions for the client: **who do we compete with,
how do we compete, and where is our defensible white-space?** Every section
earns its place by moving toward those answers — cut anything that doesn't.

## When to Activate

- All competitor profile cards from benchmark-methodology are complete and ready to assemble.
- Need to present competitive findings to a founder, leadership team, or board.
- The report must drive decisions (who to compete with, how, where the moat is) — not just document the landscape.
- Preparing a client deliverable that must be auditable and defensible.

## Client positioning brief (establish first)

Before assembling the report, establish the client's positioning brief. It
supplies:

- **Strategic tension** — the paired axes (e.g., memorability × hireability)
  that define the client's target white-space. All maps and synthesis resolve
  back to this tension.
- **Brand balance** — the intended proportional mix of the client's strategic
  emphases (e.g., 60% strategy/evidence, 25% distinctiveness, 15% craft).
  Every recommendation must be checked against this balance; flag any that
  would shift it.
- **Differentiator** — the framing principle for the executive summary and
  white-space section.
- **Target quadrant** — where the client intends to sit in the tension map;
  confirming whether that quadrant is genuinely open is the report's central
  empirical question.

## Framing principle

The whole report is organized around the client's strategic tension and
recommendations resolve back to the client's deliberate brand balance.
Recommendations that would break that balance must be flagged against it
explicitly — "this move shifts the balance from X/Y/Z toward A/B/C; confirm
intent."

## Report sections

### 1. Executive summary
3–5 takeaways, decision-first. State the most important findings in plain
language: where the client is strong, where it's exposed, who occupies its
target white-space, and the top 2–3 moves. Written so a founder/PM reads only
this and knows what to do. No methodology here.

### 2. Market landscape & category framing
Define the category and map it. Use a **multi-axis map** — at minimum a 2×2
(e.g., *brand-led <-> capability-led* × *boutique <-> enterprise-scale*), and
ideally the **client's tension plot** from `benchmark-methodology` as the
headline map. Place every profiled competitor and the client. The map should
make the client's intended position visually obvious and show how crowded (or
empty) it is.

### 3. Competitor tiers
Organize the set into **Direct / Adjacent / Aspirational** (from
`competitive-platform-analysis`). One short paragraph per tier explaining who's
in it and why it matters to the client. This sets reader expectations before
the detail.

### 4. Benchmarking matrix
The full **competitors × dimensions** table — the quantitative spine. Rows =
competitors (grouped by tier), columns = the nine benchmark dimensions (note:
dimension 9 — strategic tension — has two poles (e.g., Memorability and
Hireability for a brand-studio client; substitute the client's own paired axes);
represent them as two separate sub-columns rather than averaging them). Include
the client's own honest self-assessment as a row for contrast. Use a **heatmap**
(color or symbol scale) so strength/weakness patterns are scannable. Do **not**
add a blended total column — report dimensions separately (per the bias
controls). Call out the columns where the client leads and where it trails.

### 5. Deep dives
3–5 most instructive competitors in narrative form (from their profile cards).
Choose for instruction, not ranking: the best exemplar of the target tension
(high on both poles), the cautionary "one pole only" case, the "competent but
forgettable" archetype the client defines against, plus any direct threat. Each
deep dive: what they do, what the client should learn, what the client should
avoid.

### 6. White-space & threats
The strategic heart. Two parts:

- **White-space:** the position the client can own that rivals don't — argued
  from the maps and matrix, not asserted. Confirm whether the target quadrant
  (from the positioning brief) is genuinely open, or only partly. Argue each
  claim from at least two evidence points (map position + matrix cell).
- **Threats:** the 2–3 rivals most likely to move into that space, and what
  signal would show they are doing it.
- **Where the client must not compete:** positions already owned by a rival
  strong on both tension poles — name them so the client stops paying for them.

### 7. Recommendations & next moves
2–3 moves, each with the move, the evidence it rests on, the expected
trade-off, and whether it shifts the brand balance (flag if it does). End with
the single next action and the decision it requires.

### 8. Method & evidence appendix
How the set was scoped (tiers, exclusions), the nine dimensions and weights,
scoring rubric anchors, evidence dates, and open questions. This keeps the
report auditable — short but complete.

### QA before delivery
- [ ] Every matrix cell traces to a profile card and a dated source.
- [ ] No blended total column.
- [ ] Tension poles reported separately, never averaged.
- [ ] Executive summary reads alone and contains no methodology.
- [ ] Every recommendation checked against the client's brand balance.
- [ ] Target quadrant confirmed open or partly open with evidence.

## Pemicu

- Semua kartu dari benchmark-methodology lengkap dan perlu dirakit jadi laporan.
- Presentasi ke founder/leadership/board yang harus memicu keputusan.
- Laporan harus auditable: tiap klaim menunjuk kartu dan tanggal bukti.

**Bukan untuk:** menilai kompetitor (`hx-benchmark-methodology`); memilih kompetitor (`hx-competitive-platform-analysis`); menyusun dek investor (`investor-materials`).

## When to Use

- All competitor profile cards from benchmark-methodology are complete and ready to assemble.
- Need to present competitive findings to a founder, leadership team, or board.
- The report must drive decisions (who to compete with, how, where the moat is) — not just document the landscape.
- Preparing a client deliverable that must be auditable and defensible.


## Alur kerja

1. Tetapkan positioning brief (tension, brand balance, differensiator, target quadrant).
2. Tulis executive summary 3–5 takeaways, decision-first, tanpa metodologi.
3. Peta pasar: 2×2 + tension plot; tempatkan tiap kompetitor dan klien.
4. Tier: Direct / Adjacent / Aspirational, satu paragraf per tier.
5. Matriks benchmark: kompetitor × 9 dimensi, heatmap, tanpa kolom total; dimensi 9 dua sub-kolom.
6. Deep dive 3–5 kompetitor: pelajaran + yang harus dihindari.
7. White-space & ancaman: argumen dari peta/matriks; konfirmasi target quadrant terbuka atau sebagian.
8. Rekomendasi 2–3 langkah + cek terhadap brand balance; tandai pergeseran.
9. QA: audit trail, tidak ada angka rata-rata, ringkasan bisa dibaca sendiri.

## Perintah nyata

```bash
python3 - <<'PY'
import csv
sym={1:'▁',2:'▂',3:'▃',4:'▄',5:'█'}
rows=list(csv.DictReader(open('skor.csv'))); dims=[str(i) for i in range(1,9)]
print('| Kompetitor | '+' | '.join('D'+d for d in dims)+' |')
print('|'+'---|'*(len(dims)+1))
for r in rows: print('| '+r['competitor']+' | '+' | '.join(sym[int(r[d])] for d in dims)+' |')
PY
grep -c '^### ' report.md
grep -n 'Total' report.md
```

## Jebakan

- Jangan tambah kolom total gabungan — melanggar bias control.
- Dimensi 9 selalu dua kutub terpisah, jangan dirata-rata.
- Executive summary tidak boleh memuat metodologi.
- Tiap rekomendasi dicek terhadap brand balance; geser sedikit pun ditandai.
- Heatmap tanpa angka mentah di lampiran tidak bisa diaudit.
- Deep dive dipilih karena instruktif, bukan ranking.
- Section yang tidak menjawab "siapa, bagaimana, di mana" dipotong.

## Verifikasi
- Jalankan 2× perintah kunci; hasil harus stabil.
- Klaim selesai hanya setelah keluaran alat nyata diperiksa.

## Rujukan
- Sumber: `affaan-m/ECC` — `.agents/skills/competitive-report-structure/SKILL.md`

## Sumber

- https://github.com/affaan-m/ECC — sumber asli skill (struktur laporan benchmark)
- https://aprildunford.com/post/a-quickstart-guide-to-positioning — kerangka posisi dan white-space
- https://en.wikipedia.org/wiki/Heat_map — representasi heatmap untuk matriks skor
- https://en.wikipedia.org/wiki/Benchmarking — definisi benchmarking yang dipakai di lampiran
