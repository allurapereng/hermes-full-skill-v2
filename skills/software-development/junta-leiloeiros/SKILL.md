---
name: junta-leiloeiros
description: 'Use when querying Brazilian junta leiloeiro registries.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [brazil, junta-comercial, leiloeiros, scraping, sqlite, lgpd]
triggers:
  - mengumpulkan daftar leiloeiro resmi dari Junta Comercial per UF
  - memverifikasi matrícula dan situação leiloeiro sebelum transaksi
  - mengekspor data leiloeiros ke CSV/JSON atau menjalankan API lokal
dependencies:
  - python3 >= 3.10
  - httpx, beautifulsoup4, soupsieve, lxml, fastapi, uvicorn
  - playwright + chromium untuk portal yang butuh JS
metadata:
  hermes:
    category: software-development
    tags: [brazil, junta-comercial, leiloeiros, sqlite]
---

# junta-leiloeiros — registry leiloeiro dari Juntas Comerciais Brasil

Mengumpulkan data publik leiloeiro dari portal Junta Comercial (hingga 27 UF),
menyimpannya ke SQLite lokal, lalu mengekspor CSV/JSON atau menyajikannya lewat
API. Contoh: portal JUCEPE menampilkan 78 leiloeiro dengan `Situação de
Matrícula` (Ativa/Regular, Cancelada, Com Pendências/Irregular), nomor/data
matrícula, email, situs, dan telepon. JUCEMG merujuk Decreto 21.981/1932 dan
Instrução Normativa DREI 52/2022 untuk matrícula. Data berisi kontak pribadi —
perlakukan sebagai data pribadi (LGPD).

## When to use

- Butuh daftar leiloeiro resmi untuk satu atau semua UF, lengkap dengan status
  matrícula, sebelum memverifikasi keabsahan penjual/lelang.
- Perlu snapshot lokal yang bisa di-query ulang atau diekspor untuk analisis.
- Perlu membandingkan status antar-junta (aktif, batal, tidak teratur).

**Bukan untuk:** menilai legalitas transaksi lelang tertentu (baca
`references/legal.md` dan konsultasi profesional); mengambil data pribadi di
luar halaman publik; scraping dengan kredensial atau melewati CAPTCHA.

## Langkah kerja

1. Pasang dependensi: `pip install -r scripts/requirements.txt`; untuk portal JS:
   `playwright install chromium`.
2. Selalu mulai dengan dry-run untuk melihat rencana per UF:

```bash
python3 scripts/run_all.py --estado SP RJ --dry-run
```

3. Koleksi langsung **wajib** memakai `--allow-collect`; turunkan concurrency
   bila portal membatasi:

```bash
python3 scripts/run_all.py --estado SP RJ --concurrency 2 --allow-collect
```

4. Periksa database dan statistik per UF:

```bash
python3 scripts/db.py
```

5. Ekspor dan sajikan hanya di loopback:

```bash
python3 scripts/export.py --format csv --estado SP
python3 scripts/export.py --format json
python3 scripts/serve_api.py --host 127.0.0.1 --port 8000
```

6. Verifikasi satu record terhadap portal resmi (nomor matrícula, situação,
   nama) sebelum melaporkan hasil.

## Contoh

Skema SQLite memuat `estado`, `junta`, `matricula`, `nome`, `cpf_cnpj`,
`situacao`, `endereco`, `municipio`, `telefone`, `email`, `data_registro`, dan
`data_atualizacao`; database default ada di state dir privat.

## Edge case

- `--allow-collect` tidak diberikan → argparse menolak sebelum jaringan aktif.
- Sebagian portal memakai JS atau markup berubah; tersedia
  `scripts/web_scraper_fallback.py`, tetapi hasilnya harus diverifikasi manual.
- Satu UF gagal tidak boleh menghentikan UF lain; exit code 1 menandai ada error.
- Status bisa berubah (mis. Cancelada); selalu catat `data_atualizacao`.
- Concurrency tinggi memicu blokir; mulai dari 1–2.
- Hanya halaman publik; jangan menyimpan kolom yang tidak disajikan portal.

## Guardrail

- Hormati robots/ToS tiap portal, beri jeda, dan jangan paralel berlebihan.
- Jangan memakai atau menyimpan kredensial; tidak ada login otomatis.
- Data telepon/email/CPF-CNPJ adalah data pribadi: simpan privat, jangan
  redistribusikan, terapkan retensi dan hapus bila diminta.
- Jangan mengklaim status "resmi/aktif" tanpa verifikasi ke portal sumber.

## Kriteria selesai

- Dry-run memperlihatkan UF dan junta yang akan diambil.
- Koleksi selesai dengan error per UF tercatat; database bisa di-query.
- Ekspor CSV/JSON berhasil dan satu record diverifikasi ke sumber resmi.
- API hanya mendengarkan di 127.0.0.1.

## Sumber

- https://portal.jucepe.pe.gov.br/leiloeiros — daftar, status, dan field publik
- https://jucemg.mg.gov.br/servicos/24/OBTER+MATR%C3%8DCULA+DE+LEILOEIRO — syarat matrícula, Decreto 21.981/1932, IN DREI 52/2022
- https://leiloeiros.jucesc.sc.gov.br/site/faq.php?titulo=PERGUNTAS+FREQUENTES — FAQ portal leiloeiro JUCESC
