---
name: papers-skill
description: 'Use when searching or citing academic papers by CLI.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [papers, semantic-scholar, arxiv, citations, literature, pdf]
triggers:
  - "cari paper akademik berdasarkan topik, penulis, atau venue"
  - "butuh metadata/TL;DR/referensi dari DOI, arXiv ID, atau judul"
  - "cari paper yang mengutip sebuah paper (impact analysis)"
  - "unduh PDF arXiv lalu ekstrak teksnya"
dependencies:
  - python3 + httpx, arxiv, PyMuPDF (fitz)
  - akses HTTPS ke api.semanticscholar.org dan arxiv.org
metadata:
  hermes:
    category: software-development
---

# Papers skill

Riset literatur lewat CLI `scripts/papers.py`: Semantic Scholar (search, detail, citations),
arXiv (search, download), PyMuPDF (baca PDF). Tanpa API key.

## When to Use

- Mencari paper berdasarkan topik, penulis, atau venue, lalu memilih kandidat.
- Butuh metadata lengkap satu paper (abstract, TL;DR, daftar referensi) dari DOI/arXiv ID.
- Mencari siapa yang mengutip paper tertentu dan ingin membaca abstraknya.
- Mengunduh PDF arXiv dan merangkum isinya.

- Bukan untuk: full text berbayar di luar arXiv, OCR PDF hasil scan, atau alert sitasi real-time/RSS — skill ini request-driven dan tidak melewati paywall.

## Subcommand

| Subcommand | Kegunaan | Batas |
|---|---|---|
| `search <query> --limit N` | Semantic Scholar search | `--limit` 1–20 |
| `detail <paper_id>` | metadata, TL;DR, referensi awal | DOI / `ARXIV:<id>` / S2 paperId |
| `citations <paper_id> --limit N` | paper yang mengutip | 1–20 |
| `arxiv <query> --max-results N` | pencarian arXiv | 1–20 |
| `download <arxiv_id> --save-dir DIR` | unduh PDF arXiv | ID numerik modern |
| `read <pdf_path> --max-pages N` | ekstrak teks PyMuPDF | 1–100, default 10 |

## Alur

1. Cek dependency dengan interpreter yang sama: `python -c "import httpx, arxiv, fitz"`.
2. `search` dulu untuk memetakan kandidat; simpan paper ID, bukan hanya judul.
3. `detail <id>` sebelum `download` untuk memastikan paper yang benar dan melihat TL;DR/referensi.
4. Untuk impact: `citations <id> --limit 20`, lalu `detail` pada yang relevan.
5. `download` hanya untuk ID arXiv numerik; tentukan `--save-dir` dan catat path absolut.
6. `read <pdf>` ekstrak teks; halaman dibatasi `--max-pages` (default 10) — naikkan bertahap.
7. Sitasi di output: `[FirstAuthor et al., Year] *Title* (cites: N)`; selalu sertakan paper ID.

## Perintah nyata

```bash
python -c "import httpx, arxiv, fitz"

python scripts/papers.py search "retrieval augmented generation" --limit 10
python scripts/papers.py detail 10.48550/arXiv.2310.06825
python scripts/papers.py citations <paper_id> --limit 15
python scripts/papers.py arxiv "graph neural networks" --max-results 5
python scripts/papers.py download 2310.06825 --save-dir /root/.hermes/cache/scratch/papers
python scripts/papers.py read /root/.hermes/cache/scratch/papers/2310.06825.pdf --max-pages 12
```

## Jebakan

- **Limit di luar rentang = parser error.** `--limit`, `--max-results` maks 20; `--max-pages` maks 100.
- **Rate limit Semantic Scholar.** Anonymous tier agresif; skrip retry 429 dengan backoff, tapi `--limit` besar atau beberapa query beruntun bisa berakhir `rate limit, retries exhausted` — kurangi query, beri jeda, atau ulangi nanti.
- **Jangan crawl.** Biarkan retry bawaan bekerja; jangan menambah loop paralel ke API publik.
- **`download` hanya ID numerik modern.** Format lama (`hep-th/9901001`) ditolak; download manual kalau butuh yang lama.
- **Redirect ditolak.** Skrip tidak mengikuti redirect dan memeriksa magic `%PDF-`; respons lain dianggap error.
- **PDF >50 MiB ditolak.** File tidak ditimpa (`open(..., "xb")`), jadi download ulang ke nama yang sama akan gagal.
- **PDF hasil scan tidak punya teks.** PyMuPDF hanya ekstrak teks tertanam; hasil kosong berarti perlu OCR terpisah.
- **Output CLI berbahasa Mandarin** (`已下载`, `错误`); jangan salah membaca sebagai kegagalan.
- **Referensi dari `detail` hanya sebagian.** Daftar referensi yang dikembalikan tidak lengkap; untuk bibliografi penuh pakai Semantic Scholar/OpenAlex langsung.

## Verifikasi

- `detail` mengembalikan judul dan penulis yang cocok dengan yang diminta; paper ID tercatat.
- `download` menghasilkan file yang diawali `%PDF-` dan path absolutnya dilaporkan.
- `read` mengembalikan teks non-kosong untuk PDF bertekstur; PDF scan memberi hasil kosong (kasus gagal yang wajar).
- Kasus salah: `--limit 50` harus gagal dengan `out of range`, bukan diam-diam turun.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- scripts/papers.py

## Sumber

- https://www.semanticscholar.org/product/api — Academic Graph API: endpoint paper, citations, batas akses.
- https://api.semanticscholar.org/api-docs/rate-limits — rate limit anonymous vs ber-API-key.
- https://arxiv.org/help/api — API arXiv untuk query dan export.
- https://pymupdf.readthedocs.io/en/latest/ — dokumentasi PyMuPDF untuk ekstraksi teks.
