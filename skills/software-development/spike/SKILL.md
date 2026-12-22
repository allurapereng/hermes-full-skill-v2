---
name: spike
description: "Use when a throwaway spike must answer one question."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Spike

## When to Use

Throwaway experiments to validate an idea before build.

Use this skill when the user wants to **feel out an idea** before committing to a real build — validating feasibility, comparing approaches, or surfacing unknowns that no amount of research will answer. Spikes are disposable by design. Throw them away once they've paid their debt.

- "let me try this" / "I want to see if X works"
- "spike this out" / "before I commit to Y"
- "quick prototype of Z" / "is this even possible?"
- "compare A vs B" (002a / 002b head-to-head)

- Bukan untuk: pekerjaan yang jawabannya sudah ada di dokumentasi/kode (baca dulu), fitur yang sudah tervalidasi (langsung `plan` + implementasi), atau prototipe yang memang akan dipertahankan sebagai produk.

## When NOT to use this

- The answer is knowable from docs or reading code — just do research, don't build
- The work is production path — use the `plan` skill instead
- The idea is already validated — jump straight to implementation

## If the user has the full GSD system installed

If `gsd-spike` shows up as a sibling skill (installed via `npx get-shit-done-cc --hermes`), prefer **`gsd-spike`** when the user wants the full GSD workflow: persistent `.planning/spikes/` state, MANIFEST tracking across sessions, Given/When/Then verdict format, and commit patterns that integrate with the rest of GSD. This skill is the lightweight standalone version for users who don't have (or don't want) the full system.

## Verdict: VALIDATED | PARTIAL | INVALIDATED

```markdown
### What worked
- ...

### What didn't
- ...

### Surprises
- ...

### Recommendation for the real build
- ...
```

**VALIDATED** = the core question was answered yes, with evidence.
**PARTIAL** = it works under constraints X, Y, Z — document them.
**INVALIDATED** = doesn't work, for this reason. This is a successful spike.

## Comparison spikes

When two approaches answer the same question (002a / 002b), build them **back to back**, then do a head-to-head comparison at the end:

```markdown
## Head-to-head: pdfjs vs camelot

| Dimension | pdfjs (002a) | camelot (002b) |
|-----------|--------------|----------------|
| Extraction quality | 9/10 structured | 7/10 table-only |
| Setup complexity | npm install, 1 line | pip + ghostscript |
| Perf on 100-page PDF | 3s | 18s |
| Handles rotated text | no | yes |

**Winner:** pdfjs for our use case. Camelot if we need table-first extraction later.
```

## Frontier mode (picking what to spike next)

If spikes already exist and the user says "what should I spike next?", walk the existing directories and look for:

- **Integration risks** — two validated spikes that touch the same resource but were tested independently
- **Data handoffs** — spike A's output was assumed compatible with spike B's input; never proven
- **Gaps in the vision** — capabilities assumed but unproven
- **Alternative approaches** — different angles for PARTIAL or INVALIDATED spikes

Propose 2-4 candidates as Given/When/Then. Let the user pick.

## Output

- Create `spikes/` (or `.planning/spikes/` if the user is using GSD conventions) in the repo root
- One dir per spike: `NNN-descriptive-name/`
- `README.md` per spike captures question, approach, results, verdict
- Keep the code throwaway — a spike that takes 2 days to "clean up for production" was a bad spike

## Attribution

Adapted from the GSD (Get Shit Done) project's `/gsd-spike` workflow — MIT © 2025 Lex Christopherson ([gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done)). The full GSD system offers persistent spike state, MANIFEST tracking, and integration with a broader spec-driven development pipeline; install with `npx get-shit-done-cc --hermes --global`.

## Perintah

```bash
mkdir -p spikes/001-pdf-extract && cd spikes/001-pdf-extract
# tulis probe sekecil mungkin, lalu catat hasil mentahnya
python3 probe.py | tee result.txt; echo "exit=$?"
git rev-parse --short HEAD > base-commit.txt   # commit saat spike dibuat
```

Cari spike yang belum punya verdict (harus kosong sebelum menutup batch):

```bash
find spikes -name README.md -exec grep -L "Verdict:" {} \;
```

Bandingkan dua pendekatan dengan data yang sama, bukan ingatan:

```bash
for d in $(ls -d spikes/002a-* spikes/002b-* 2>/dev/null); do printf "%s: " "$d"; grep -h "seconds\|MB\|score" "$d/result.txt" 2>/dev/null | head -3; done
```

## Jebakan

- Spike berubah jadi kode produksi ("sekalian dirapikan") → waktu habis di luar pertanyaan awal.
- Pertanyaan tidak ditulis di README sebelum mulai → hasil tidak bisa dinilai VALIDATED/PARTIAL/INVALIDATED.
- Membandingkan A vs B dengan mesin/data/hari berbeda; jalankan back-to-back di lingkungan sama.
- Data hasil hanya di terminal, tidak disimpan (`tee result.txt`) → klaim tidak bisa diulang.
- Menambah fitur di tengah jalan; timebox dan satu pertanyaan per spike.
- Menghapus spike sebelum verdict ditulis; yang dibuang kodenya, bukan catatannya.

## Verifikasi

- `find spikes -name README.md -exec grep -L "Verdict:" {} \;` tidak mengeluarkan berkas.
- Setiap README memuat pertanyaan, pendekatan, hasil terukur, dan satu verdict.
- Angka di verdict bisa dilacak ke `result.txt`/command yang tercatat.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/core-method.md` — Core method

## Sumber

- https://www.jamesshore.com/v2/books/aoad1/spike_solutions — definisi spike solution, timebox, dan kapan dibuang.
- http://www.extremeprogramming.org/rules/spike.html — spike sebagai teknik XP untuk mengurangi risiko.
- https://github.com/gsd-build/get-shit-done — asal alur GSD `/gsd-spike` (state persisten, MANIFEST).
