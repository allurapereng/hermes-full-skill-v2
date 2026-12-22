# Referensi yang diserap (GitHub + publik), 26 Nov 2026

Format: sumber → apa yang diambil → dipakai di mana.

## Design system editorial

1. `github.com/nexu-io/open-design` — `design-systems/warm-editorial/DESIGN.md`
   - Palet paper `#FAF7F2`, ink `#1C1A17`, accent terakota `#C0512F`, forest `#2F5B4F`, muted `#8A817A`.
   - Skala tipe 12·14·16·20·28·40·56·80; leading 1,6 body / 1,2 display; tracking −0,02em >40px; satu aksen per layar; tanpa gradien.
   - **Dipakai**: palet §1, skala §2, aturan satu aksen.

2. `github.com/cgartlab/edic-design-system`
   - Arsitektur token (OKLCH) tanpa build.
   - **Dipakai**: gagasan token paper/ink/accent/muted sebagai konstanta.

3. `nsimona.github.io/hairline` — reset CSS editorial
   - `text-wrap: balance` pada heading, `pretty` paragraf; heading weight-400; hierarki lewat ukuran; kicker; lede; tabular figures.
   - **Dipakai**: hierarki-lewat-ukuran, balanced wrap manual, kicker + lede.

4. `github.com/wigtn/wigtn-plugins` — `design-system-reference/styles/editorial.md`
   - "Less interface, more atmosphere; curated, not assembled; restrained".
   - **Dipakai**: larangan menambah panel yang tidak menambah informasi.

## Poster & komposisi generatif

5. `github.com/sergiomrebelo/evo-poster`
   - Prinsip letterpress: condensed untuk kalimat panjang, extended untuk pendek; kepentingan lewat ukuran; optimasi dengan batas legibilitas.
   - **Dipakai**: pemilihan condensed vs bold; legibilitas sebagai gate.

6. `github.com/Ron-Caster/Poster-Script`
   - `positions.json` (name/x/y/w/h/align) + generator Pillow.
   - **Dipakai**: template posisi yang reproducible/auditable.

7. `github.com/gitstq/PosterForge`
   - Template YAML/JSON, palet + harmoni, auto-wrap, preset ukuran.
   - **Dipakai**: pemisahan data vs render.

8. `github.com/Y-Research-SBU/PosterGen` (CVPR Findings 2026)
   - Agen: Parser → Curator (storyboard) → Layout (3 kolom) → Styling (palet + hierarki).
   - **Dipakai**: urutan kerja cerita → storyboard → layout → styling.

9. `github.com/yihong0618/GitHubPoster`
   - Poster SVG dari data; palet berbasis data.
   - **Dipakai**: strip data (chip region) dan konsistensi warna.

10. `github.com/alimama-creative/PosterMaker` (CVPR 2025)
    - Penekanan pada text rendering akurat.
    - **Dipakai**: gate teks tidak garbled + ukur lebar teks nyata sebelum menggambar.

## Prinsip dari lapangan kita (jangan diulang salahnya)

- 6 entri teks-headline: 93,69–96,80 (rata-rata 94,89) → parameter teks bukan penggerak skor.
- Kriteria juri news-image: "each story clear from its picture" → gambar per cerita wajib.
- Panel tambahan (WHAT MOVED) menurunkan skor (94,35 vs 96,80).
- Vision pernah berhalusinasi angka → verifikasi dari kode/data.
