---
name: citation-management
description: "Use when BibTeX or DOIs need verified metadata."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Citation management

Mengelola sitasi yang bisa diaudit: cari identitas paper, ubah DOI/PMID/arXiv menjadi metadata
yang benar, bersihkan dan deduplikasi BibTeX, lalu validasi sebelum masuk naskah. Prinsipnya:
identitas paper dibuktikan lewat agency pendaftar (Crossref/DataCite/PubMed), bukan ditebak
dari judul; metadata yang tidak ditemukan tidak boleh dikarang.

## When to Use

- Use when mencari paper spesifik di Google Scholar/PubMed atau mencari paper seminal di bidang
  tertentu.
- Use when mengubah daftar DOI/PMID/arXiv ID menjadi BibTeX, atau mengekstrak metadata lengkap
  (penulis, judul, jurnal, tahun).
- Use when memvalidasi sitasi yang sudah ada, memeriksa duplikat, atau merapikan BibTeX yang
  kacau dari berbagai sumber.
- Use when menyusun bibliografi manuskrip/tesis dan butuh format konsisten serta cocok dengan
  klaim di teks.
- Bukan untuk: menulis naskah akademik itu sendiri (pakai `academic-writing-skills` /
  `research-paper-writing`), atau menilai kualitas ilmiah paper (itu peer review). Untuk
  pencatatan di Zotero pakai `zotero-skills`.

## Alur kerja

1. **Kumpulkan identifier**: DOI (paling stabil), PMID, arXiv ID, atau query judul. Simpan satu
   identifier per baris; jangan campur format dalam satu kolom.
2. **Resolve identitas** lewat agency: `api.crossref.org/works/<doi>` (Crossref) atau
   `https://doi.org/<doi>` untuk redirect. Cek judul, penulis pertama, tahun, jurnal.
3. **Ambil BibTeX**: content negotiation `Accept: application/x-bibtex` pada URL DOI; atau
   bangun entri dari JSON bila field hilang.
4. **Bersihkan**: normalisasi field (author `Family, Given and ...`, tahun 4 digit, DOI tanpa
   URL), buang field kosong; jangan mengubah key yang sudah dirujuk `\cite{}` tanpa memetakan.
5. **Deduplikasi** berdasarkan DOI kanonik (lowercase), bukan judul; preprint dan versi jurnal
   bukan duplikat otomatis — pertahankan jika keduanya dirujuk.
6. **Validasi**: setiap DOI resolve (302/200), tahun/venue cocok, penulis tidak terpotong;
   cek retraction/correction terpisah.
7. **Render**: `pandoc --citeproc` dengan `--bibliography` dan `--csl`; bandingkan sitasi dalam
   teks dengan entri yang dipakai.

## Perintah nyata

Catatan penting: bundel ini **tidak menyertakan skrip** `scripts/doi_to_bibtex.py`,
`format_bibtex.py`, `validate_citations.py`, `search_google_scholar.py` (lihat
`references/asli.md`). Perintah di bawah adalah pengganti yang benar-benar berjalan dengan
`curl`/`jq`/`pandoc`.

```bash
# 1) metadata + identitas (output nyata terverifikasi)
curl -s -m 20 "https://api.crossref.org/works/10.1038/s41586-021-03819-2" \
  | jq -r '.message | "\(.author[0].family) (\(.issued."date-parts"[0][0])). \(.title[0]). \(.container-title[0]). https://doi.org/\(.DOI)"'
# -> Jumper (2021). Highly accurate protein structure prediction with AlphaFold. Nature. https://doi.org/10.1038/s41586-021-03819-2

# 2) BibTeX langsung lewat content negotiation DOI
curl -sL -m 20 -H "Accept: application/x-bibtex" https://doi.org/10.1038/s41586-021-03819-2
# -> @article{Jumper_2021, title={...}, DOI={10.1038/s41586-021-03819-2}, ...}

# 3) cari kandidat (judul/penulis) — pakai ini, bukan scraping Scholar
curl -s -m 20 "https://api.crossref.org/works?query.bibliographic=AlphaFold&rows=5&select=DOI,title,issued" \
  | jq -r '.message.items[] | "\(.DOI)\t\(.title[0])"'

# 4) pastikan DOI resolve
curl -sI -m 15 https://doi.org/10.1038/s41586-021-03819-2 | head -1   # -> HTTP/2 302
```

```python
# 5) deduplikasi BibTeX berdasarkan DOI (tanpa dependensi)
import re
from pathlib import Path

t = Path("refs.bib").read_text(encoding="utf-8")
entries = re.split(r"\n(?=@)", t)
seen, out = set(), []
for e in entries:
    m = re.search(r'DOI\s*=\s*[{"]([^}"\s]+)', e, re.I)
    key = m.group(1).lower() if m else e[:200]
    if key in seen:
        print("dup:", key)
        continue
    seen.add(key)
    out.append(e)
Path("refs.dedup.bib").write_text("\n".join(out), encoding="utf-8")
print(len(entries), "->", len(out))
```

```bash
# 6) render bibliografi dengan pandoc (CSL dari Zotero style repo)
pandoc paper.md --citeproc --bibliography=refs.dedup.bib --csl=apa.csl -o paper.docx

# 7) cek entri yang punya DOI tanpa field tahun
grep -c '^@' refs.dedup.bib
grep -n 'year *=' refs.dedup.bib | wc -l
```

## Jebakan

- **Skrip upstream tidak dibundel.** Jangan menjalankan `python scripts/doi_to_bibtex.py`;
  berkasnya tidak ada. Pakai `curl` + `jq` + `pandoc` seperti di atas.
- **DOI resolve hanya membuktikan identitas**, bukan bahwa paper mendukung klaim naskah. Baca
  abstrak/isi sebelum mengutip.
- **Preprint vs jurnal bukan duplikat otomatis** (arXiv vs Nature, versi konferensi vs extend);
  simpan keduanya bila naskah merujuk keduanya, dan bedakan key-nya.
- **Auto-fix yang mengubah key** memutus `\cite{}` di teks; selalu review diff dan pertahankan
  key lama bila sudah dipakai.
- **Metadata hasil mesin bisa salah/kurang** (nama penulis korporat, halaman, volume); jangan
  mengarang nilai yang tidak ada — tandai `[tidak tersedia]` atau cek ulang.
- **Retraksi/koreksi tidak terlihat di metadata dasar**; cek Retraction Watch/Crossref update.
- **Jangan compile TeX tak tepercaya dengan shell-escape**; BibTeX adalah teks inert, tapi
  file `.bib` bisa disisipi perintah jika diproses tanpa sanitasi.
- **Rate limit**: Crossref API publik jujur; pakai `mailto=` untuk polite pool, jeda antar
  batch, jangan paralel agresif. Jangan kirim naskah privat/kredensial ke layanan pihak ketiga.
- **Encoding**: nama dengan diakritik (`Žídek`) rusak jika file ditulis latin-1; simpan UTF-8.

## Verifikasi

- Setiap DOI yang dipertahankan membalas 302/200 dari `doi.org`; jumlah entri = jumlah DOI unik.
- Judul, penulis pertama, tahun, dan venue di entri cocok dengan respons Crossref (bandingkan
  minimal 4 field).
- Deduplikasi: hitung `grep -c '^@'` sebelum/sesudah; duplikat yang dihapus terdaftar dan tidak
  ada key yang masih dirujuk teks hilang.
- `pandoc --citeproc` selesai tanpa warning `citation not found`; daftar pustaka memuat semua
  key yang dikutip.
- Uji negatif: masukkan DOI palsu → script/curl harus gagal, bukan menghasilkan entri kosong.
- Cek retraksi untuk paper yang menjadi klaim utama.

## Rujukan

- `references/asli.md`
- `references/detailed-guide.md`

## Sumber

- https://www.crossref.org/documentation/retrieve-metadata/rest-api/ — endpoint REST dan contoh query.
- https://www.crossref.org/documentation/retrieve-metadata/content-negotiation/ — BibTeX/CSL via `Accept`.
- https://pandoc.org/MANUAL.html — `--citeproc`, `--bibliography`, `--csl`.
- https://www.retractionwatch.com/ — sumber retraksi/koreksi untuk pengecekan terpisah.
