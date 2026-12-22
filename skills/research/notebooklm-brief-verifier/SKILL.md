---
name: notebooklm-brief-verifier
description: "Use when comparing a NotebookLM brief with its sources."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: research-hub
tags: [research, notebooklm, verification, citations, evidence, research-hub]
triggers: ["check this NotebookLM brief against the source bundle", "verify NotebookLM missed or hallucinated", "compare downloaded NotebookLM notes to cluster papers", "audit brief before sending to advisor"]
dependencies: [research-hub]
metadata:
  hermes:
    category: research
---

# notebooklm-brief-verifier

NotebookLM bagus untuk brief yang enak dibaca, tetapi bisa:

- Melewati sumber yang ada di bundel (diam-diam — tanpa error).
- Membuat klaim yang tidak didukung bundel sumber.
- Mempertentangkan klaim antar sumber tanpa menandai konflik.
- Menggeneralisasi melampaui data ("studies show...") padahal satu paper sempit.

Skill ini memverifikasi brief yang sudah diunduh terhadap bundel sumber asli yang
diunggah `research-hub`, supaya user tahu bagian mana yang layak dikutip. Bukti bahwa
ini perlu: studi 2025 menemukan NotebookLM membawa risiko klinis/teknologis yang harus
diuji sebelum dipakai (`arXiv:2505.01955`), dan evaluasi source-grounded AI menunjukkan
akurasi bergantung pada sumber yang benar-benar dibaca (MDPI *Applied Sciences* 16(21) 10557).

## When to use

- "Check this NotebookLM brief against the source bundle."
- "Verify whether NotebookLM missed or hallucinated anything important."
- "Compare downloaded NotebookLM notes to the cluster papers."
- "Audit this brief before I send it to my advisor."

**Bukan untuk:** membuat brief-nya (→ `research-hub notebooklm generate`);
membandingkan paper satu sama lain (→ `literature-triage-matrix`); audit klaim tingkat
manuskrip (→ `academic-writing-skills`); memeriksa angka/dataset/split
(→ `research-analysis-verifier`); meringkas satu paper (→ `paper-summarize`).

## Evidence contract

Gunakan `../research-hub/references/source-claim-audit.md` dan
`../research-hub/references/research-protocol.md` (keduanya ada di skill `research-hub`).
Sebutan sitasi dan kalimat bertentangan yang berdekatan hanyalah **sinyal saring**.
Penilaian support/contradiction final butuh passage sumber versi yang sama pada tingkat
bukti yang dibutuhkan klaim. Bila berkas bersama tidak tersedia, pakai aturan minimum
di sini dan sebutkan celah bukti yang tersisa.

## Inputs

- `references/inputs.md` — bentuk bundel & brief yang diharapkan
- Brief NotebookLM (`.md`/`.txt`) + daftar sumber yang diunggah (`cluster`/`manifest`)

## Method

- `references/method.md` — urutan pemeriksaan klaim
- `references/report-template.md` — template laporan 7 bagian + contoh

Ringkas alurnya:
1. Baca brief **satu kali**; catat nomor baris untuk dikutip.
2. Bandingkan dengan manifest bundel dulu; buka berkas sumber hanya untuk klaim yang
   diprioritaskan menurut kepentingan keputusan, dalam batas bacaan yang dinyatakan.
3. Untuk tiap klaim load-bearing: tandai `supported` / `unsupported` / `contradicted` /
   `unchecked`, dengan passage sumbernya.
4. Klaim yang dilewati tetap disebut; batas bacaan tidak boleh dijadikan sertifikat.

## Output

Laporkan klaim yang dinilai/total, seksi sumber yang benar-benar dibaca, klaim
load-bearing yang belum dicek, batas akses/versi, dan status selesai
(partial/bounded). Brief yang atribusinya rapi **tidak otomatis** terverifikasi.

Laporan in-conversation (default tanpa menulis berkas), 7 bagian: cakupan sebutan
sumber, klaim tanpa atribusi/tidak didukung, kontradiksi yang dicek ke sumber,
generalisasi berlebihan, klaim yang sudah dicek, prompt lanjutan untuk NotebookLM,
dan verdict (`reliable for` / `use with caution for` / `do not cite without spot-check`).

Bila passage sumber mendukung brief dalam cakupan yang dinyatakan, laporan boleh pendek
— itu fitur, bukan bug.

## Edge case

- **Manifest tidak ada** → hanya briefnya; laporkan sebagai `bounded`, jangan mengklaim
  cakupan penuh.
- **Sumber di bundel tak bisa dibuka (PDF rusak/gambar)** → tandai `unchecked`, jangan
  mengisi dengan pengetahuan umum.
- **Brief memakai sitasi bernomor tapi bundle tanpa nomor** → cocokkan lewat judul/passage,
  sebutkan ketidakcocokan penomoran.
- **Sumber saling bertentangan** → tulis keduanya sebagai `contradicted`, jangan pilih
  yang paling nyaman.
- **Batas bacaan tercapai** → hentikan dan nyatakan sisa klaim belum dicek.
- **Prompt follow-up** → sarankan pertanyaan spesifik, bukan "perbaiki semua".

## Guardrail

- Jangan menulis ulang brief — itu tugas NLM.
- Jangan menulis ke `.research/` atau `.paper/`; ini verifikasi, bukan setup workspace.
- Jangan OCR gambar di dalam PDF untuk "membuktikan" klaim.
- Jangan menyimpulkan dukungan dari "general knowledge" — hanya dari bundel sumber.
- Jangan menyuruh user mengabaikan NLM; sebut bagian yang bisa dipercaya dan yang perlu
  di-spot-check.

## Token-saving

- Baca brief sekali; kutip nomor baris, jangan baca ulang.
- Manifest dulu, baru berkas sumber yang relevan; catat berkas yang dibuka.
- Cache laporan di `.research_hub/artifacts/<cluster>/brief-verify-<ts>.md` hanya bila
  user minta "save this report".

## Kriteria selesai

- Verdict + cakupan (klaim dicek/total, berkas dibaca) tercantum.
- Tiap klaim `unsupported`/`contradicted` punya passage pembanding.
- Klaim `unchecked` disebut eksplisit, bukan dihitung sebagai lulus.

## Sumber

- https://arxiv.org/abs/2505.01955 — "Generative AI in clinical practice: ... NotebookLM", 4 Mei 2025
- https://www.mdpi.com/2076-3417/16/21/10557 — evaluasi source-grounded AI (akurasi, batas pengetahuan)
- https://github.com/WenyuChiou/research-hub/blob/master/skills/notebooklm-brief-verifier/SKILL.md — SKILL upstream
- `../research-hub/references/source-claim-audit.md`, `../research-hub/references/research-protocol.md`
