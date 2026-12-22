---
name: seo-schema
description: "Validate and generate Schema.org JSON-LD markup."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [seo, schema-org, json-ld, structured-data, rich-results]
triggers:
  - mendeteksi, memvalidasi, atau membuat structured data Schema.org di sebuah halaman
  - memperbaiki error JSON-LD atau memeriksa peluang rich results
  - memilih tipe schema yang tepat (Organization, Article, Product, LocalBusiness)
dependencies:
  - URL halaman yang bisa diakses publik atau sumber HTML lokal
  - Python 3 untuk validasi JSON lokal (opsional)
metadata:
  hermes:
    category: software-development
    tags: [seo, schema-org, json-ld, structured-data]
    related_skills: [internal-linking]
---

# SEO Schema — JSON-LD, rich results, dan validasi

Structured data yang benar adalah data yang **jujur dan bisa diverifikasi**. Fokus
skill ini: mendeteksi format markup, memilih tipe Schema.org, menulis JSON-LD,
lalu memvalidasi terhadap aturan Google rich results.

## When to use

- Mendeteksi, memvalidasi, atau membuat Schema.org structured data pada satu halaman atau seluruh situs.
- Pengguna bertanya soal JSON-LD, rich results, Microdata/RDFa, atau kenapa markup tidak muncul di SERP.
- Menganalisis peluang markup (tipe apa yang cocok untuk halaman ini) dan memeriksa tipe yang sudah deprecated.
- Tugas utamanya adalah schema validation, bukan audit SEO menyeluruh.

**Bukan untuk:** audit SEO umum (title/meta/Core Web Vitals — pakai skill SEO lain);
implementasi front-end framework atau hosting; menulis konten halaman itu sendiri;
menggarap markup di balik login yang tidak diizinkan.

## Langkah kerja

1. **Ambil sumber halaman.** `curl -sL "$URL" -o page.html` (atau pakai HTML lokal). Simpan sebagai artefak supaya bisa diulang.
2. **Deteksi format.** Cari JSON-LD, Microdata, dan RDFa sekaligus; Google memprioritaskan JSON-LD tetapi ketiganya valid.
3. **Inventaris tipe.** Klasifikasikan halaman (Organization, LocalBusiness, Article/NewsArticle, Product, Event, FAQPage, BreadcrumbList, WebSite). Satu halaman boleh punya beberapa blok `@graph`.
4. **Cek properti wajib + disarankan** untuk tipe terpilih (lihat tabel ringkas di `references/asli.md` dan dokumentasi Schema.org/Google); cek juga apakah tipe masih didukung Google. `references/schema-types.md` dari upstream tidak ikut dibundel — ambil dari repo sumber bila perlu.
5. **Tulis JSON-LD** dengan data nyata. Jangan mengarang rating, harga, penulis, atau ulasan; placeholder harus ditandai jelas untuk diisi pengguna.
6. **Validasi**: parse JSON, cek `@context`, `@type`, tipe data, URL absolut, format tanggal ISO 8601, dan konsistensi dengan isi halaman yang terlihat.
7. **Laporkan** temuan per halaman: tipe terdeteksi, error, peringatan, dan saran perbaikan.

## Perintah nyata

```bash
# 1) Deteksi ketiga format markup
curl -sL "https://example.com/post" -o /tmp/page.html
grep -c 'application/ld+json' /tmp/page.html
grep -o 'itemscope\|itemprop="[^"]*"' /tmp/page.html | sort | uniq -c | head
grep -o 'typeof="[^"]*"' /tmp/page.html | sort | uniq -c | head
```

```bash
# 2) Ekstrak semua blok JSON-LD dan validasi sintaksnya
python3 - <<'PY'
import json, re, pathlib
html = pathlib.Path("/tmp/page.html").read_text(errors="ignore")
blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S | re.I)
print(f"blok JSON-LD: {len(blocks)}")
for i, b in enumerate(blocks):
    try:
        data = json.loads(b)
        tipe = data.get("@type") if isinstance(data, dict) else [d.get("@type") for d in data.get("@graph", [])]
        print(i, "OK", tipe)
    except Exception as e:
        print(i, "RUSAK", e)
PY
```

```bash
# 3) Validasi manual di browser (tidak ada API publik untuk keduanya)
#    - https://search.google.com/test/rich-results   (eligible rich result + error)
#    - https://validator.schema.org/                 (validasi kosakata Schema.org)
```

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Judul yang sama dengan H1",
  "author": {"@type": "Person", "name": "Nama Penulis"},
  "datePublished": "2026-01-15",
  "dateModified": "2026-02-01",
  "image": ["https://example.com/img/cover.jpg"],
  "publisher": {
    "@type": "Organization",
    "name": "Nama Penerbit",
    "logo": {"@type": "ImageObject", "url": "https://example.com/logo.png"}
  },
  "mainEntityOfPage": {"@type": "WebPage", "@id": "https://example.com/post"}
}
```

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Nama Perusahaan",
  "url": "https://example.com",
  "logo": "https://example.com/logo.png",
  "sameAs": ["https://www.linkedin.com/company/contoh"]
}
```

```json
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "Nama Usaha",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "Jl. Contoh 1",
    "addressLocality": "Bandung",
    "postalCode": "40111",
    "addressCountry": "ID"
  },
  "telephone": "+62-22-0000000",
  "openingHours": "Mo-Fr 09:00-17:00",
  "geo": {"@type": "GeoCoordinates", "latitude": -6.9175, "longitude": 107.6191}
}
```

## Tipe yang sudah dibatasi/dipensiunkan

- **FAQPage**: rich result hanya untuk situs pemerintah dan kesehatan (dibatasi Agustus 2023); markup tetap valid secara semantik.
- **HowTo**: rich result dihapus September 2023.
- **SpecialAnnouncement**: deprecated 31 Juli 2025.
- **CourseInfo, EstimatedSalary, LearningVideo**: retired Juni 2025.
- **ClaimReview**: retired dari rich results Juni 2025.

Jangan menyarankan tipe di atas sebagai jalan mendapat rich result; cek dokumentasi Google terbaru sebelum menjanjikan tampilan SERP.

## Jebakan

- **Kurang `@context`** atau `@type` salah kaprah (mis. `Article` untuk halaman produk) — validator lolos, rich result tidak.
- **Tipe data salah**: `ratingValue` berupa string, `price` tanpa `priceCurrency`, tanggal bukan ISO 8601.
- **URL relatif** pada `image`, `url`, `logo`, `item` — wajib absolut.
- **Markup vs konten tak sinkron**: rating/ulasan di JSON-LD tidak ada di halaman → risiko manual action.
- **Placeholder ikut terkirim** (`"[Company Name]"`), atau blok `@graph` dengan `@id` yang tidak saling merujuk.
- **`@graph` dan array**: `@type` bisa berupa list; jangan hanya cek `isinstance(str)`.
- **JSON-LD di dalam komentar/HTML yang dirender JS**: `curl` tidak melihatnya; render dulu atau baca response API.
- **Beberapa blok Organization ganda** di situs yang sama — pilih satu sumber kebenaran (biasanya di layout).

## Verifikasi

- Parse ulang semua blok setelah edit: jumlah blok sama, semua `json.loads` sukses.
- Bandingkan nilai wajib dengan isi halaman yang terlihat (judul, penulis, tanggal, harga).
- Uji satu halaman sah dan satu halaman dengan sengaja merusak `@context`; validator harus membedakan keduanya.
- Cantumkan hasil Rich Results Test / validator.schema.org, bukan hanya "sudah diperbaiki".

## Sumber

- https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data
- https://schema.org/
- https://search.google.com/test/rich-results
- https://validator.schema.org/

## Referensi lokal

- `references/asli.md` — materi sumber asli (deteksi, validasi, status tipe)
- `references/schema-types.md` — **tidak dibundel**; aslinya di https://github.com/AgriciDaniel/claude-seo
- https://github.com/AgriciDaniel/claude-seo — sumber upstream
