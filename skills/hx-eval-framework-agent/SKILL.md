---
name: hx-eval-framework-agent
description: 'Use when bandingkan framework agent: skor + smoke nyata.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: engineering
tags: [agent, framework, benchmark, pydantic-ai, smolagents, smoke-test]
triggers: [pilih framework agent, bandingkan pydantic-ai smolagents, skor smoke tool-call, migrasi framework agent]
dependencies: [python3, venv, pip, curl]
metadata:
  hermes:
    category: engineering
    sumber_utama: https://github.com/pydantic/pydantic-ai
    mode: M6
    tags: [agent, framework, benchmark, pydantic-ai, smolagents, smoke-test]
    related_skills: [hx-m-delegate-cli, hx-eval-framework-agent]
---

# Evaluasi framework agent dengan angka, bukan kesan

Repo framework (pydantic-ai, smolagents, agno, crewAI, autogen, langchain) punya README yang semuanya
terlihat bagus. Yang membedakan hanya hal terukur: waktu pasang, bobot dependensi, apakah tool-call
benar-benar jalan, dan apakah gagal dengan jelas saat model mati. Skrip di sini menghasilkan skor itu —
dijalankan terhadap **stub OpenAI-compatible lokal**, jadi tanpa kunci API dan bisa diulang.

Ambang lulus: `install_ok` + `smoke_ok` + jejak hasil tool (`tool_result_42`) + tidak menelan error
koneksi. Yang gagal satu butir dicatat gagal, bukan "perlu dicoba lagi".

## When to use

- Harus memilih satu framework agent untuk kode baru dan butuh alasan yang bisa diaudit.
- Framework incumben terasa berat; ingin bukti angka sebelum migrasi.
- Review PR yang menambah dependensi framework: jalankan skor ini di mesin reviewer.

Bukan untuk: mengukur kualitas LLM, atau benchmark tugas nyata multi-langkah (ini smoke, bukan eval mutu).

## Prasyarat

- `python3` (3.11+), `venv`, port 8843 bebas (stub), disk ~1,5 GB untuk 3 venv.
- Nama paket + ekstra OpenAI: `pydantic-ai-slim[openai]`, `smolagents[openai]`, `agno[openai]`.
  Tanpa ekstra `openai`, dua yang terakhir gagal impor — itu bukan temuan framework, itu salah pasang.
- Jaringan hanya untuk `pip install`; eksekusi smoke murni lokal.

## Prosedur

1. Siapkan lab dari `~/.hermes/labs/uji-framework-agent` (lihat `references/lab-skoring.md`): `stub_openai.py`,
   `harness.py`, satu `smoke_<fw>.py` per framework. Tiap framework punya venv sendiri — jangan digabung.
2. Jalankan stub: `python3 stub_openai.py 8843 &` lalu cek `curl -s http://127.0.0.1:8843/stat`.
3. Skor satu framework per panggilan (venv terisolasi, timeout 240 dtk):
```bash
python3 harness.py pydantic-ai | tee -a skor.jsonl
python3 harness.py smolagents  | tee -a skor.jsonl
python3 harness.py agno        | tee -a skor.jsonl
```
4. Baca `stat` stub untuk memastikan tool benar-benar dieksekusi (bukan hanya 200 dari server):
```bash
curl -s http://127.0.0.1:8843/stat   # tool_result_42 harus true
```
5. Kontrol negatif per framework pemenang — arahkan ke port mati dan pastikan error muncul:
```bash
STUB=http://127.0.0.1:8844/v1 ./venv-pydantic-ai/bin/python smoke_pydantic_ai.py 2>&1 | tail -1
```
6. Isi kartu skor (6 dimensi) dan hitung: `smoke_ok` (bobot 3), `install_ok` (2), `site_mb` terbalik (2),
`install_s` terbalik (1), lisensi (1), pesan error jelas (1). Framework dengan `smoke_ok=false` tidak
boleh menang walau dependensinya paling kecil.
7. Ulangi seluruh langkah sekali lagi; skor yang berubah >30% berarti lingkungan tidak stabil — ulangi
   sebelum menyimpulkan.

## Kriteria bukti

- `skor.jsonl` berisi 3 baris JSON; minimal satu framework `smoke_ok: true` dengan `tool_result_42: true`.
- `pick()` (netral): timeout terkecil + `site_mb` terkecil menang di antara yang lulus.
- Kontrol negatif: `ModelConnectionError` (pydantic-ai) / `ConnectionError` lain, bukan sukses senyap.
- Angka `site_mb` dan `install_s` berasal dari venv baru, bukan venv berisi paket lain.

## Jebakan

- Ekstra `[openai]` wajib; tanpa itu `ImportError`/`ModuleNotFoundError` menyerupai framework rusak.
- pydantic-ai: `@agent.tool` untuk tool yang butuh `RunContext`, `@agent.tool_plain` untuk yang tidak — dekorator tertukar muncul sebagai error tipe saat smoke, bukan bug framework.
- smolagents `CodeAgent` mengharapkan blok kode Python, bukan `tool_calls` JSON — untuk stub, pakai
  `ToolCallingAgent`. Ini sifat desain, bukan cacat.
- smolagents mengirim observasi tool sebagai `role:user` berisi teks `Observation:`; stub yang hanya
  memeriksa `role:tool` akan memanggil tool berulang sampai `max_steps`.
- `pip install pydantic-ai` menarik paket penuh; yang diukur `pydantic-ai-slim` supaya adil.
- Versi tidak dipatok = skor tidak bisa dibandingkan antar minggu. Catat versi di kartu skor.
- Jangan menjalankan harness di venv proyek; `site_mb` jadi bengkak dan tak berarti.

## Verifikasi

1. Tiga framework lulus dua putaran dengan angka sama (stabil): tercatat di `verification.md`.
2. Jejak tool nyata: `tool_result_42=true` dan balasan final memuat `42`.
3. Kontrol negatif: endpoint mati → error koneksi, bukan output kosong.
4. Versi terpasang dicatat (pydantic-ai-slim 2.83.0, smolagents 1.26.1, agno 3.3.5 pada 2026-12-19).

## Rujukan

- https://github.com/pydantic/pydantic-ai · https://github.com/huggingface/smolagents · https://github.com/agno-agi/agno
- https://github.com/crewAIInc/crewAI-examples · https://github.com/microsoft/autogen · https://github.com/langchain-ai/langchain
- Lab + kartu skor: `references/lab-skoring.md` · dork pemilihan kandidat: `references/dorks.md`

## Sumber diperiksa

- `https://pydantic.dev/docs/ai/tools-toolsets/tools` — tool didaftarkan via `@agent.tool` (butuh `RunContext`), `@agent.tool_plain` (tanpa konteks), atau argumen `tools`; toolset menggabungkan banyak tool sekaligus (dibuka 2026-12-21).
- `https://huggingface.co/docs/smolagents/en/guided_tour` — `CodeAgent` menulis tool-call sebagai potongan Python (butuh sandbox), `ToolCallingAgent` memakai JSON terstruktur; default kelas berbeda, jadi harness harus eksplisit (dibuka 2026-12-21).
