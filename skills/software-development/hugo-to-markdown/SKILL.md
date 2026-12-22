---
name: hugo-to-markdown
description: 'Use when converting a local Hugo site to plain Markdown.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [hugo, markdown, migration, shortcodes, front-matter, static-site]
triggers:
  - "konversi situs Hugo lokal jadi Markdown polos tanpa runtime Hugo"
  - "inventaris shortcode, render hook, dan front matter Hugo"
  - "ganti shortcode/partial/data-backed content dengan teks Markdown"
  - "validasi hasil konversi masih menyisakan sintaks Hugo"
dependencies:
  - python3 (stdlib; tanpa jaringan)
  - repo Hugo lokal sebagai input
metadata:
  hermes:
    category: software-development
---

# Hugo to markdown

Mengubah konten situs Hugo menjadi Markdown + YAML front matter yang berdiri sendiri,
tanpa shortcode, render hook, atau template Go yang aktif.

## When to Use

- Ingin memindahkan dokumentasi/blog dari Hugo ke generator Markdown lain (Docusaurus, MkDocs, Obsidian).
- Perlu inventaris aturan situs: content root, shortcode, render hook, frekuensi front matter.
- Ada shortcode `include`/`embed-md`/`table-children` yang menarik konten dari file/template lain.
- Perlu memastikan hasil konversi tidak menyisakan `{{< ... >}}`, path absolut, atau `<script>`.

- Bukan untuk: menjalankan/membangun situs Hugo (`hugo server`, `hugo build`), instalasi tema/Go module, atau konversi situs yang kontennya dihasilkan runtime JS — skill ini tidak mengeksekusi template.

## Aturan konversi

- Pertahankan Markdown polos + YAML front matter.
- Ganti atau wujudkan konstruksi khusus Hugo (shortcode, render hook, data lookup).
- Pertahankan makna bila rendering persis tidak bisa direproduksi dengan aman.
- Pilih teks Markdown eksplisit daripada sintaks template Hugo yang hidup.
- Bedakan **contoh literal** sintaks Hugo (di dalam code fence/docs) dari fitur aktif sebelum mengubah apa pun.

## Alur

1. Temukan content root nyata: `hugo.toml`/`hugo.yaml`/`hugo.json`, `config/*`, `contentDir`, module mounts, dan `contentDir` per bahasa.
2. Baca `archetypes/*` untuk bentuk front matter yang diharapkan.
3. Baca konfigurasi front matter: alias tanggal (`date`, `publishDate`, `lastmod`), urutan fallback (`:fileModTime`, `:filename`), dan metadata lain yang diinferensi.
4. Baca `data/*` bila shortcode/partial mengambil konten terstruktur dari sana.
5. Baca template shortcode di `layouts/_shortcodes/` atau `layouts/shortcodes/`; klasifikasikan tiap shortcode: embedded, custom, inline; argumen named/positional; block vs self-closing.
6. Baca render hook di `layouts/_markup/` (link, image, heading, codeblock).
7. Ikuti shortcode `include`-style ke file konten yang dirujuk bila situs menyusun konten dari fragmen bersama.
8. Konversi satu file atau satu seksi koheren sekaligus; catat shortcode yang tidak bisa dipetakan.
9. Validasi output dengan `check_standard_markdown.py`, lalu spot-check diff dan link.

## Perintah nyata

```bash
# inventaris aturan situs (JSON; --output menolak menimpa file yang sudah ada)
python3 scripts/inventory_hugo_rules.py --site-root /path/to/hugo-site
python3 scripts/inventory_hugo_rules.py --site-root /path/to/hugo-site \
  --output /path/to/inventory.json

# validasi hasil konversi: shortcode, template action, path absolut, <script>
python3 scripts/check_standard_markdown.py --root /path/to/output
python3 scripts/check_standard_markdown.py --root /path/to/output --json

# sisa front matter TOML (+++) yang belum dinormalisasi ke YAML
grep -rln '^+++' /path/to/output | head
```

## Jebakan

- **Jangan jalankan template/shortcode/Go expression.** Tidak ada eksekusi; semua diterjemahkan secara statis.
- **Jangan anggap file konten sebagai input tepercaya.** Jangan jalankan `hugo`, `npm install`, `go install`, atau installer jaringan kecuali user memintanya.
- **`{{< >}}` vs `{{% %}}`.** `{{< >}}` menyisipkan HTML mentah; `{{% %}}` dirender lewat Markdown. Menyamakan keduanya mengubah output.
- **Contoh literal di halaman docs.** Situs yang mendokumentasikan Hugo sering menaruh shortcode di code fence; jangan mengubahnya menjadi teks biasa.
- **`--output` gagal bila file sudah ada.** Skrip membuka dengan mode `x`; hapus atau pakai nama baru setiap run.
- **Path shortcode bisa dua lokasi.** `layouts/shortcodes/` adalah lokasi klasik; versi baru memakai `layouts/_shortcodes/` — inventaris memeriksa keduanya.
- **Front matter TOML vs YAML.** Konten Hugo bisa `+++` (TOML); output wajib YAML `---`, dan tipe data (tanggal, array) harus tetap sah.
- **Tanggal tanpa field `date`.** Hugo mengisi dari `publishDate`/`lastmod`/mtime/nama file; jangan mengarang tanggal.
- **Alias, `slug`, `url`.** Ketiganya memengaruhi URL publik; jangan dibuang tanpa memetakan redirect.
- **Page bundle & resource.** Gambar/lampiran di samping `index.md` dirujuk dengan path relatif; setelah dipindah, tautan bisa putus.
- **Shortcode `include`/`embed-md`.** Konten yang tampak berasal dari fragmen; tanpa mengikuti rujukan, halaman hasil kehilangan isi.
- **`ref`/`relref` dan render hook link.** Perlu diubah menjadi link Markdown biasa; validasi keberadaan target.

## Verifikasi

- `inventory_hugo_rules.py` menunjukkan daftar shortcode/render hook/front matter yang menjadi dasar keputusan.
- `check_standard_markdown.py` bersih: tidak ada `{{<`, `{{%`, template action, path absolut `/Users/|/home/`, atau `<script>`.
- Spot-check 3 halaman: satu polos, satu dengan shortcode custom, satu dengan include/data.
- Hitung jumlah file sebelum/sesudah; tidak ada halaman hilang.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/conversion-workflow.md
- references/front-matter-and-content.md
- references/links-assets-and-validation.md
- references/shortcodes-and-render-hooks.md
- scripts/check_standard_markdown.py
- scripts/inventory_hugo_rules.py

## Sumber

- https://gohugo.io/content-management/shortcodes/ — shortcode bawaan dan sintaks `{{< >}}` / `{{% %}}`.
- https://gohugo.io/content-management/front-matter/ — format front matter dan field tanggal/alias.
- https://gohugo.io/render-hooks/introduction — render hook `_markup` untuk link, image, heading.
- https://gohugo.io/content-management/organization/ — content root, page bundle, dan struktur direktori.
