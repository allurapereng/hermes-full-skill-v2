---
name: geo-llmstxt
description: "Use when auditing or writing a site llms.txt file."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# llms.txt — audit dan penyusunan

`llms.txt` adalah **proposal** (Jeremy Howard, September 2024): satu berkas Markdown di
`https://domain/llms.txt` yang memberi agen ringkasan situs, tautan penting, dan fakta kunci.
Ibarat `robots.txt` yang mengatakan apa yang *tidak* boleh di-crawl, `llms.txt` mengatakan apa
yang *paling berguna* dibaca. Skill ini mengaudit berkas yang ada dan menyusun yang baru —
read-only terhadap situs target.

## When to Use

- Use when user punya/menginginkan `llms.txt` atau `llms-full.txt` dan minta dicek atau ditulis.
- Use when membandingkan isi `llms.txt` dengan navigasi/sitemap: halaman penting hilang, link
  mati, atau deskripsi basi.
- Use when perlu memverifikasi format (H1, blockquote, jumlah entri, panjang deskripsi) sebelum
  menerbitkan.
- Bukan untuk: `robots.txt`, `sitemap.xml`, metadata SEO/OpenGraph, atau strategi konten GEO
  umum (pakai `geo-proposal`/skill SEO). Bukan juga untuk mengklaim "semua AI memakai llms.txt" —
  adopsi tidak dijamin.

## Alur kerja

1. **Cek keberadaan**: `curl -sI https://<domain>/llms.txt` dan `llms-full.txt`; catat status
   HTTP (200, 301, 404). Ikuti redirect dan catat URL final.
2. **Ambil isi** dan periksa struktur: baris pertama `# <Nama Situs>` (hanya satu H1), lalu
   blockquote `> ...` < 200 karakter, lalu section `##`.
3. **Crawl pembanding**: navigasi utama + `sitemap.xml`. Daftar halaman penting yang TIDAK ada
   di `llms.txt`, dan entri `llms.txt` yang URL-nya mati/redirect.
4. **Cek akurasi fakta**: deskripsi bisnis harus cocok dengan homepage saat ini (harga, fitur,
   lokasi). Jangan biarkan klaim lama.
5. **Audit kualitas entri**: tiap entri `[Judul](URL): deskripsi` — URL absolut (atau resolve
   relatif dengan benar), deskripsi 10-30 kata, urut prioritas, total 10-30 entri.
6. **Susun draf** bila diminta, dengan section `## Docs`, `## Optional`, dan fakta kunci; jangan
   menambah fluff marketing.
7. **Validasi** tautan dan format, lalu serahkan draf; jangan menerbitkan ke situs tanpa
   persetujuan eksplisit.

## Perintah nyata

```bash
# status berkas (tanpa mengunduh isi)
curl -sI -m 15 https://example.com/llms.txt | head -5
curl -s -o /dev/null -w 'llms.txt=%{http_code}\n' -m 15 https://example.com/llms.txt
curl -s -o /dev/null -w 'llms-full.txt=%{http_code}\n' -m 15 https://example.com/llms-full.txt

# contoh nyata: llmstxt.org sendiri membalas 200 untuk /llms.txt
curl -s -o /dev/null -w '%{http_code}\n' -m 15 https://llmstxt.org/llms.txt   # -> 200

# lihat 40 baris pertama untuk audit struktur
curl -s -m 20 https://example.com/llms.txt | head -40

# hitung entri dan cek semua tautan
grep -cE '^\s*-\s*\[[^]]+\]\(https?://' llms.txt
grep -oE 'https?://[^)]+' llms.txt | sort -u | while read -r u; do
  printf '%s %s\n' "$(curl -s -o /dev/null -m 10 -L -w '%{http_code}' "$u")" "$u"
done
```

Format yang diuji:

| Aturan | Nilai |
| --- | --- |
| Baris pertama | `# Nama Situs` (satu H1) |
| Ringkasan | blockquote `>` di bawah H1, < 200 karakter |
| Section | `## Docs`, `## Optional` (dan section lain bila perlu) |
| Entri | 10-30 total, `[Judul](URL): deskripsi` |
| Deskripsi | 10-30 kata, spesifik |
| Urutan | halaman terpenting lebih dulu di tiap section |

```markdown
# [Site Name]

> [One-sentence description of what the site/business does. Keep under 200 characters.]

## Docs

- [Page Title](https://example.com/page-url): Concise description of what this page covers and why it matters.
- [Another Page](https://example.com/another-page): Description of content.

## Optional

- [Less Critical Page](https://example.com/optional-page): Description.
```

## Jebakan

- **Ini proposal, bukan standar yang dijamin dibaca semua crawler.** Jangan menjanjikan ranking,
  sitasi, atau persentase adopsi tanpa studi bertanggal. Skill ini juga tidak mengukur adopsi.
- **H1 harus baris pertama dan hanya satu**; blockquote tepat setelahnya, < 200 karakter.
- **Jumlah entri 10-30**; lebih dari itu mengaburkan prioritas, kurang dari itu tidak berguna.
  Taruh halaman paling otoritatif lebih dulu di tiap section.
- **URL relatif**: resolve terhadap lokasi berkas; untuk draf baru pakai URL absolut agar tidak
  ambigu saat di-cache.
- **`llms-full.txt` opsional**; jangan menganggap 404 pada berkas ini sebagai kegagalan.
- **Jangan menyalin klaim basi** — cocokkan harga/fitur/lokasi dengan homepage hari ini.
- **Bahasa marketing** ("revolutionary", "best-in-class") bukan deskripsi; tulis apa yang ada.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
  Jangan mengunggah draf ke host publik bila belum diminta.
- **Markdown bukan HTML**; link harus `[teks](url)`, bukan `<a href>`.
- **Section `## Optional`** untuk halaman sekunder yang boleh diabaikan agen; jangan masukkan
  halaman kritis ke sana.

## Verifikasi

- Status `llms.txt` (dan `llms-full.txt`) tercatat sebelum/sesudah; URL final setelah redirect.
- Stuktur lolos: satu `#` di baris pertama, ada `>` < 200 char, semua section `##`.
- Uji negatif: satu URL 404 yang disisipkan ke draf harus terdeteksi oleh pemeriksa tautan,
  bukan lolos sebagai entri sah.
- Jumlah entri 10-30 dan tiap deskripsi 10-30 kata (hitung dengan `wc`/skrip).
- Semua URL di berkas membalas 2xx/3xx ke halaman yang benar; tidak ada 404.
- Halaman penting dari sitemap yang hilang sudah dicatat sebagai temuan.
- Fakta (harga, fitur, lokasi) cocok dengan homepage versi hari ini.
- Tidak ada perubahan pada situs target; draf diserahkan sebagai berkas usulan.

## Rujukan

- `references/asli.md`

## Sumber

- https://llmstxt.org/ — spesifikasi v2.1 dan contoh format resmi.
- https://github.com/AnswerDotAI/llms-txt — diskusi komunitas dan berkas contoh.
- https://llmstxt.org/llms.txt — contoh nyata berkas (dicek 200 pada audit ini).
