---
name: gemini-deep-research
description: 'Use when multi-step cited research runs via Gemini.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Gemini deep research

## When to use

- Pertanyaan butuh riset multi-langkah otonom dengan sumber terutip (analisis pasar, literatur, scan kompetitor).
- Ingin memulai run Gemini Deep Research, polling progres, lalu mengambil laporan akhir.
- Web search singkat tidak cukup dan butuh laporan terstruktur berbasis sumber.

- Bukan untuk: pencarian satu fakta cepat, scraping satu halaman (pakai `web_extract`), atau riset tanpa `GEMINI_API_KEY`.

## Alur kerja

1. Siapkan lingkungan: Python 3.8+, `pip install -r requirements.txt` (httpx), dan `GEMINI_API_KEY` lokal.
2. Rancang query spesifik dan format output. Tampilkan ke user estimasi waktu 2-10 menit dan biaya sebelum `--query`.
3. Jalankan `python3 scripts/research.py --query "..."`; catat interaction ID dari keluaran.
4. Poll dengan `--status <ID>` atau `--wait <ID>`; `--stream` tidak boleh dipakai sebelum job dimulai.
5. Ambil hasil: default markdown, `--json` untuk data terstruktur, `--raw` untuk respons API mentah.
6. Follow-up pakai `--continue <ID> --query "..."`; riwayat lokal bisa dilihat dengan `--list`.
7. Kembalikan ringkasan + sitasi; bila status error/timeout, laporkan apa adanya, jangan mengarang laporan.

## Perintah kunci

```
export GEMINI_API_KEY=your-api-key-here
python3 scripts/research.py --query "Research the history of Kubernetes"
python3 scripts/research.py --query "Compare Python web frameworks" \
  --format "1. Executive Summary\n2. Comparison Table\n3. Recommendations"
python3 scripts/research.py --status <interaction_id>
python3 scripts/research.py --continue <interaction_id> --query "Follow-up question"
python3 scripts/research.py --list --limit 10
```

Exit code: `0` sukses, `1` error API/config/timeout, `130` dibatalkan user (Ctrl+C).

## Jebakan

- API key harus lokal; jangan commit, cetak, atau kirim di query.
- Cache local menulis ID/status/timestamp; history lama bisa memuat prompt. Serialisasi penulisan cache bila paralel.
- Timeout atau Ctrl+C hanya menghentikan tunggu lokal; job remote tetap berjalan dan tetap ditagih.
- Model preview dan harga berubah; verifikasi sebelum dipakai.
- Output riset tetap bisa salah; verifikasi klaim penting ke sumber primer.

## Verifikasi

- Jalankan `scripts/research.py --list` untuk memastikan job tercatat.
- Cek exit code dan status akhir; bandingkan jumlah sitasi dengan laporan.
- Uji tanpa API key: harus gagal jelas (exit 1), bukan laporan kosong dianggap sukses.

## Sumber

- https://ai.google.dev/gemini-api/docs
- https://aistudio.google.com/
- https://ai.google.dev/gemini-api/docs/pricing
