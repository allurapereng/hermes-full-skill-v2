# Prompt juri make.fun, verbatim (5 kriteria) + cara lulus tiap kriteria

Sumber: `RULES.txt` kit token-radar-01 (dinyatakan "word for word" oleh panitia).
Juri = model di gateway make.fun, reasoning high, ≤12.100 output token per vonis.

## Instruksi inti
> "Rank by these criteria, the most important first.
> 1. A working radar: the board covers every protocol on the snapshot's watchlist, ranks the pre-token
>    ones by an implied value it states, and the screenshots and the code agree; a screen with no data
>    or code behind it counts for nothing. The watchlist is the floor, never the ceiling.
> 2. The value model: the implied value follows from the snapshot's own figures, the protocol's TVL,
>    its seven-day growth and how long it has run with no token, and not from a hardcoded list of names;
>    the board separates protocols whose token already trades from those still to come.
> 3. Farm plans: each protocol's plan gives concrete steps with what they cost and how long they take, not slogans.
> 4. The dashboard as a page: sortable and filterable, readable at a glance, with a detail view for each protocol.
> 5. It looks made: a chosen palette, consistent spacing, type that reads, not a framework pasted wholesale."
> "Go through the criteria in order, find the first one where they differ, and let that decide unless a
> later one differs by much more."

## Aritmetika skor (penting)
- Tiap game = dua panggilan (urutan A/B ditukar). Panggilan memberi **0.5 + margin/10** (margin 1–5).
- Skor game = rata-rata dua panggilan. Menang tipis (margin 1) hanya 0.6 vs 0.4 → **rancang untuk margin**.
- Kriteria diputuskan pada **perbedaan pertama** → kriteria 1 hampir menentukan; estetika kriteria terakhir.

## Cara lulus tiap kriteria (diperiksa `juris5.py`)
| # | syarat terukur |
|---|---|
| 1 | 100% watchlist ada di board · implied_value positif tiap baris · farm_steps 3–12 · 3–4 screenshot |
| 2 | ≥2 field turunan snapshot (tvl/growth/umur) · ≥2 nilai `subject` (launch/product/trading) · **nol** nama protokol hardcoded |
| 3 | >90% baris menyebut biaya `$` DAN durasi (hari/jam) |
| 4 | ada sort + filter + detail view (dan pencarian bila muat) |
| 5 | palet inti ≤16 warna (yang dipakai ≥2×) · ≥8 variabel CSS · ≤3 deklarasi font |

## Konsekuensi teknis lain
- Input juri: **3 screenshot dulu**, lalu teks source yang **dipotong pada 65.536 byte**.
  Nama berkas berurutan + fungsi bernama semantik (A7) supaya pemotongan tidak membuang bukti penting.
- Gate menolak: URL di atribut HTML, screenshot >512 KiB, kode diminifikasi, implied value seragam.
- Starter terukur: dashboard ~29,5 KB (ruang ~35 KB), screenshot 1440×900 **137–219 KB** (ruang 90–200 KB/gambar)
  → menambah bukti tidak harus memotong konten.

## Alat
`python3 /root/makefun/juris5.py --repo <repo>` → `JURIS5.json` (exit 3 bila ada kriteria gagal).
