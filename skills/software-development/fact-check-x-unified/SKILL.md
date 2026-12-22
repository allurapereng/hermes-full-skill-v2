---
name: fact-check-x-unified
description: 'Use when comparing LLM answers with cited fact checks.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [fact-checking, citations, llm-evaluation, evidence, pipeline]
triggers:
  - membandingkan jawaban beberapa platform/LLM beserta kutipannya
  - memisahkan draf belum terverifikasi dari kesimpulan berbukti
  - menjalankan pipeline verifikasi per knowledge point dengan sumber otoritatif
dependencies:
  - python3 >= 3.10
  - tiga skill upstream yang sudah direview di FACTCHECK_SKILLS_DIR
  - izin jaringan/akun dan penulisan lokal sesuai kebijakan pengguna
metadata:
  hermes:
    category: software-development
    tags: [fact-checking, citations, evidence, llm-evaluation]
---

# fact-check-x-unified — pipeline fact-check bertahap

Tiga tahap terpisah: `llm-answer-reference-compare` mengumpulkan jawaban dan
kutipan; `fact-check-x-knowledge-compare` membandingkan knowledge point secara
lokal tanpa internet; `fact-check-x-authoritative-verify` memverifikasi tiap
knowledge point ke sumber otoritatif secara paralel. Prinsipnya: tahap capture
hanya mengumpulkan, tahap comparison hanya membandingkan sumber yang diberikan,
dan tahap authority baru mencari bukti eksternal. Draf tidak boleh dilaporkan
sebagai kesimpulan terverifikasi.

## When to use

- Perlu membandingkan jawaban beberapa platform untuk pertanyaan yang sama,
  lengkap dengan kutipan dan bukti, lalu menunjukkan mana yang belum terverifikasi.
- Memiliki `results.json` hasil capture dan ingin membuat laporan perbandingan
  serta verifikasi otoritatif per knowledge point.
- Perlu paket laporan yang dapat diaudit (empat laporan + bukti per klaim).

**Bukan untuk:** mencari "kebenaran" di tahap comparison (tidak boleh online);
mengganti review manusia untuk klaim medis/hukum berisiko tinggi; memverifikasi
tanpa izin jaringan/akun; pemakaian skill upstream yang belum direview.

## Langkah kerja

1. Set `FACTCHECK_SKILLS_DIR` ke direktori absolut `skills` dari distribusi
   upstream yang sudah diperiksa, lalu cek resolusi dependensi:

```bash
export FACTCHECK_SKILLS_DIR="<path-absolut>/skills"
python3 scripts/fact_check_x.py locate
```

2. Siapkan perbandingan dari hasil capture:

```bash
python3 scripts/fact_check_x.py prepare-comparison \
  --results <results.json> --run-dir <run>
```

3. Setiap tahap berhenti di gerbang persetujuan: baca laporan, lalu
   `acknowledge-stage --stage capture|comparison|authority --token <token>
   --decision continue|revise|stop` sesuai keputusan pengguna.
4. Lengkapi comparison lalu siapkan authority:

```bash
python3 scripts/fact_check_x.py complete-comparison \
  --results <results.json> --run-dir <run> --analysis <analysis.json>
python3 scripts/fact_check_x.py prepare-authority --run-dir <run>
```

5. Cari bukti otoritatif per knowledge point (paralel, default 12 worker):

```bash
python3 scripts/fact_check_x.py search-authority --run-dir <run> --max-workers 12
python3 scripts/fact_check_x.py finalize-authority --run-dir <run>
```

6. Periksa artefak: `01-capture-report.html`, `02-comparison-report.html`,
   `03-authority-report.html`, `04-final-report.html`, `capture/results.json`,
   `authority/verification.json`, dan paket zip final.

## Contoh

Klasifikasi yang lazim dipakai saat menilai klaim: *Supported*, *Refuted*, atau
*NotEnoughInfo* (kerangka FEVER). Pipeline ini tidak menetapkan label otomatis;
setiap knowledge point menyimpan request, evidence, assessment, dan result
sendiri agar bisa diaudit.

## Edge case

- `FACTCHECK_SKILLS_DIR` salah/tidak lengkap → `locate` gagal; perbaiki path.
- Jangan menambah atau mengganti kutipan pada tahap capture; hanya boleh
  melengkapi teks sumber yang sama bila parameter pencarian tepercaya diizinkan.
- Hanya klaim yang **berbeda** antar-platform yang diunggah ke layer cloud;
  klaim yang sama tidak dikirim.
- Bila anchor otoritatif yang layak sudah ada, jangan ulangi pencarian.
- Token gerbang kedaluwarsa/salah → tahap berikutnya menolak; minta persetujuan
  ulang, bukan melewati gerbang.
- Keputusan `revise` atau `stop` harus dihormati; jangan lanjut otomatis.

## Guardrail

- Jangan memaparkan draf/penilaian awal sebagai kesimpulan terverifikasi.
- Jangan mengarang sumber, kutipan, atau status bukti; catat "tidak ada sumber
  relevan" bila pencarian buntu.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Hormati izin jaringan, akun, dan penulisan lokal; jangan mengunggah data
  sensitif ke layanan pihak ketiga.
- Pertahankan field kontrak dan bahasa asli data; terjemahkan hanya interaksi.

## Kriteria selesai

- Keempat laporan dan artefak per tahap ada di `run-dir`.
- Setiap klaim punya evidence/assessment/result; perbedaan platform tercatat.
- Verifikasi otoritatif selesai dengan bukti dan batas bukti yang jelas.
- Keputusan gerbang tercatat; tidak ada tahap yang dilewati.

## Sumber

- https://arxiv.org/html/2603.00267v1 — multi-source, multi-agent evidence retrieval
- https://fever.ai/dataset/fever.html — label Supported/Refuted/NotEnoughInfo
- https://arxiv.org/html/2602.18693 — verifikasi klaim multi-sumber dan disagreement
