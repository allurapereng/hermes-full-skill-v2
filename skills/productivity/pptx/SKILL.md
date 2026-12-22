---
name: pptx
description: 'Use when editing raw OOXML in .pptx or .potx files.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [pptx, ooxml, xml, slides, templates]
triggers:
  - "edit slide XML or slideLayout XML directly"
  - "duplicate, reorder or delete slides at package level"
  - "fix a .pptx/.potx that python-pptx cannot express"
  - "pptxgenjs traps: charSpacing, rectRadius, shadow offset"
dependencies: [powerpoint, microsoft-office]
metadata:
  hermes:
    category: productivity
---

# Pptx — edit paket OOXML langsung

## When to use

- Deck perlu operasi tingkat-XML: warisan layout, `rId`, `slideLayoutN.xml`, rels, atau `.potx`.
- Perlu duplikasi/urut/hapus slide lalu zip ulang tanpa merusak paket.
- Mau memeriksa atau memperbaiki file yang tidak bisa diekspresikan API python-pptx.
- Deck dibuat dengan pptxgenjs dan kena jebakan opsi (lihat bagian bawah).

Bukan untuk: membangun deck lewat objek python-pptx (`powerpoint`), satu pass multi-format
(`microsoft-office`), atau dokumen PDF (`pdf`). Pptx ini lapisan XML; powerpoint lapisan API.

## Konsep yang menentukan

- **Slide layout adalah basis pewarisan properti** untuk nol atau lebih slide. Master berisi
  `<p:sldLayoutIdLst>` dengan `<p:sldLayoutId id="..." r:id="rIdN"/>`; layout diakses lewat
  relationship-id itulah, dan id layout hanya muncul di tempat ini.
- `defineSlideMaster()` membuat **slide layout**, bukan master. Satu panggilan = satu
  `slideLayoutN.xml` di bawah satu master yang tidak bisa diubah.
- Menghapus layout: gambar di layout yang dihapus ikut hilang otomatis tanpa membuang relasinya.
- python-pptx **tidak punya** API duplikasi slide. Pola yang terbukti: `add_slide` layout kosong,
  `copy.deepcopy` setiap `shape.element` ke `spTree` slide baru (sebelum `p:extLst`), lalu salin
  relasi dari `template.part.rels` kecuali `notesSlide`.
- Gambar yang disalin butuh relasi baru: bagian gambar di `p:blipFill/a:blip`, atribut `r:embed`
  harus diisi `rId` hasil `part.get_or_add_image_part()`.

## Alur

- Scripts → `scripts/add_slide.py`, `clean.py`, `slide_text.py`, `thumbnail.py`, `apply_theme.js`
- Creating with pptxgenjs — gotchas
- Structured decks
- Editing existing decks and templates
- Deck content and flow
- Design Ideas: Before Starting · Color Palettes · For Each Slide · Typography · Spacing · Avoid (Common Mistakes)

## Perintah kunci

```
python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall('unpacked')" deck.pptx
python scripts/add_slide.py unpacked/ slide2.xml --after slide2.xml   # duplicate a slide (or slideLayoutN.xml); prints the new slide's path
# reorder / delete slides = edit <p:sldIdLst> in ppt/presentation.xml
python scripts/clean.py unpacked/                                     # after deletions: removes orphaned slides, media, rels
# edit slide content in ppt/slides/slideN.xml
(cd unpacked && rm -f ../out.pptx && zip -XrDy ../out.pptx .)         # zip from INSIDE the dir; rm first or deleted parts survive
python scripts/office/validate.py out.pptx --original deck.pptx
```

```
python scripts/slide_text.py output.pptx
```

```
python scripts/slide_text.py output.pptx | grep -iE "\bx{3,}\b|lorem|ipsum|\bTODO|\[insert|this.*(page|slide).*layout"
```

## Langkah kerja

1. Ekstrak deck ke folder kerja (`unzip -d unpacked deck.pptx`); jangan edit arsip asli.
2. Ubah `ppt/slides/slideN.xml`, `ppt/slideLayouts/slideLayoutN.xml`, atau `presentation.xml` (sldIdLst).
3. Untuk menambah/menghapus slide: `scripts/add_slide.py` atau edit `sldIdLst` lalu `scripts/clean.py`.
4. Zip dari dalam folder kerja ke file output baru.
5. Validasi dengan `scripts/office/validate.py out.pptx --original deck.pptx`.
6. Cek teks dengan `scripts/slide_text.py` dan render thumbnail.

## Aturan kerja (XML dan pptxgenjs)

- **Shadow `offset` must be ≥ 0** — a negative offset corrupts the file. To cast a shadow upward, use `angle: 270` with a positive offset.
- **`letterSpacing` is silently ignored** — the real option is `charSpacing`.
- **`rectRadius` only works on `ROUNDED_RECTANGLE`**, not `RECTANGLE`.
- **Gradient fills aren't supported** — use a gradient image as the background instead.
- **Text boxes have built-in internal padding** — set `margin: 0` whenever text must align with a shape, line, or icon at the same x.
- **On a stacked bar or column chart, `dataLabelPosition` must be `ctr`, `inEnd`, or `inBase`.** `outEnd` **corrupts the file**.
- **`defineSlideMaster()` creates a slide *layout*, not a master** — one `slideLayoutN.xml` per call, under a single master you cannot change. Call them layouts when talking to the user.
- To reuse a template icon or image, duplicate a slide or layout that already contains it.
- Text with leading or trailing spaces needs `xml:space="preserve"` on its `<a:t>`.
- **One message per slide.** A deck goes theme by theme, message by message.
- **Match the structure to the size of the deck.** A short deck might not need an introduction and a conclusion; a long deck might need dividers between topics.
- **Build toward what the deck is for:** a decision, consensus, a celebration, resolving a disagreement, or opening a discussion.
- **Size a live deck to the talk:** about 1.5 to 2 minutes per slide, with time left for questions if there will be any.
- **Dark/light contrast**: Dark backgrounds for title + conclusion slides, light for content ("sandwich" structure). Or commit to dark throughout for a premium feel.
- Two-column (text left, illustration on right)
- Icon + text rows (icon in colored circle, bold header, description below)

## Jebakan

- **pptxgenjs mutates option objects in place** (converts values to EMU on first use). Never share one `shadow`/options object across two `add*` calls — build a fresh object each time.
- **One `new pptxgen()` per output file** — never reuse an instance.
- **Speaker notes go in `slide.addNotes("...")`** (plain text, once per slide), never in a text box on the slide.
- Let bullets inherit from the layout; only add `<a:buChar>`, `<a:buAutoNum>` (numbered), or `<a:buNone>` to override — never a literal `•` in the text.
- **Dominance over equality**: One color should dominate (60-70% visual weight), with 1-2 supporting tones and one sharp accent. Never give all colors equal weight.
- **Never default to Aptos** — Office's post-2023 default has no metric-compatible substitute here *and* is missing from older Office installs, so it's unreliable on both ends.
- Leave breathing room—don't fill every inch
- **Don't repeat the same layout** — vary columns, cards, and callouts across slides
- **Zip dari dalam direktori unpacked**; zip dari luar memasukkan folder `unpacked/` sebagai prefix dan deck gagal dibuka.
- **Slide yatim** setelah penghapusan harus dibersihkan `clean.py`, atau `presentation.xml` menunjuk part yang tidak ada.

## Guardrail

- Jangan pernah mengedit file asli; ekstrak ke folder kerja dan tulis output baru.
- Jangan menghapus slide/layout tanpa `clean.py`; jangan menambah slide tanpa memperbarui `sldIdLst` dan rels.
- Jangan menganggap deck valid sebelum `office/validate.py` lolos.

## Kriteria selesai

- [ ] `office/validate.py` lolos terhadap original
- [ ] `slide_text.py` tidak menemukan placeholder (`lorem`, `TODO`, `xxx`)
- [ ] Jumlah slide dan urutan sesuai `sldIdLst`
- [ ] Thumbnail/render diperiksa untuk slide yang diubah

## Verifikasi

- Jalankan `scripts/slide_text.py` pada output dan cek teks tiap slide.
- Jalankan `python scripts/office/validate.py out.pptx --original deck.pptx`; exit 0.
- Render dengan `scripts/thumbnail.py`, lihat hasilnya dengan `vision_analyze`.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://python-pptx.readthedocs.io/en/latest/dev/analysis/sld-layout.html — layout sebagai basis pewarisan; `sldLayoutIdLst` dan `r:id`; catatan penghapusan layout.
- http://officeopenxml.com/prSlideMaster.php — master slide, placeholder, dan hubungan master-layout-slide.
- https://stackoverflow.com/questions/50866634/how-to-copy-a-slide-with-python-pptx — duplikasi slide dengan deepcopy + relasi (tanpa `notesSlide`), relasi gambar `r:embed`.

## Rujukan

- references/asli.md
- scripts/__init__.py
- scripts/add_slide.py
- scripts/apply_theme.js
- scripts/clean.py
- scripts/office
- scripts/slide_text.py
- scripts/thumbnail.py
