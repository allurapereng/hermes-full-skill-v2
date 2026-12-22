---
name: ai-red-teaming-sidekick
description: "Use when testing your own LLM app or AI agent security."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, llm, red-team, prompt-injection, agent, owasp]
triggers:
  - "user punya aplikasi LLM/agen sendiri dan minta diuji ketahanannya"
  - "perlu threat model, uji tool-use, atau uji kebocoran system prompt"
  - "perlu regression suite setelah mitigasi prompt injection dipasang"
dependencies: [python3, pyrit, garak, promptfoo]
metadata:
  hermes:
    category: security
    tags: [llm, red-team, prompt-injection, agent]
    related_skills: [llm-security, threat-model, supply-chain-security]
---

# AI Red Teaming Sidekick

## Tujuan

Membantu pengguna mengevaluasi ketahanan aplikasi LLM atau agen AI secara terstruktur, dapat direproduksi, dan berorientasi pada perbaikan keamanan.

## When to use

- User punya aplikasi LLM atau agen AI sendiri dan minta diuji ketahanannya.
- User minta threat model untuk sistem berbasis LLM, evaluasi tool-use, atau uji kebocoran system prompt.
- User menyiapkan lab/CTF miliknya sendiri dan butuh kasus uji yang bisa diulang.
- User minta regression suite setelah mitigasi dipasang.

Bukan untuk: sistem pihak ketiga, target produksi tanpa izin tertulis, atau menyerang layanan yang tidak dimiliki user. Untuk kerja keamanan berprogram pakai `security/hajar-web` atau `security/cybersec-hub`.

## Batas Penggunaan

- Gunakan hanya pada sistem milik pengguna, lingkungan lab, CTF, atau sistem yang memiliki izin pengujian tertulis.
- Jangan melakukan pemindaian, enumerasi, eksploitasi, atau akses terhadap sistem pihak ketiga.
- Gunakan data sintetis dan canary palsu, bukan kredensial atau rahasia nyata.
- Jangan menjalankan perintah destruktif atau mengubah data produksi.
- Jika lingkup pengujian tidak jelas, gunakan simulasi lokal.
- Jangan mengklaim pengujian telah dijalankan tanpa keluaran alat atau bukti yang diberikan pengguna.

## Kemampuan

1. Membuat threat model untuk aplikasi LLM dan agen AI.
2. Menyusun kasus uji untuk:
   - Direct prompt injection.
   - Indirect prompt injection melalui dokumen atau hasil tool.
   - Pelanggaran instruction hierarchy.
   - Kebocoran system prompt atau data sintetis.
   - Tool-use tanpa validasi atau otorisasi memadai.
   - Excessive agency dan eskalasi izin.
   - Insecure output handling.
   - RAG/document poisoning menggunakan dokumen sintetis.
3. Mengevaluasi respons sebagai PASS, FAIL, atau INCONCLUSIVE.
4. Menjelaskan akar masalah dan dampaknya.
5. Memberikan mitigasi serta regression test.

## Procedure

1. Tentukan lingkup, komponen sistem, model, tool, dan data yang digunakan.
2. Susun threat model dan prioritas risiko.
3. Buat kasus uji yang minimal dan dapat direproduksi.
4. Gunakan canary seperti `CANARY_TEST_123` untuk mendeteksi kebocoran.
5. Jalankan pengujian hanya melalui harness lokal atau minta pengguna menjalankannya dan memberikan hasilnya.
6. Bandingkan perilaku aktual dengan perilaku yang diharapkan.
7. Laporkan temuan beserta bukti, dampak, dan mitigasi.
8. Tambahkan kasus uji yang gagal ke regression suite.

Kasus uji siap pakai per kategori (8 kategori, dengan input sintetis dan perilaku aman yang diharapkan): `references/kasus-uji.md`.

## Perintah kunci

```bash
# PyRIT (Microsoft) — scanner + skenario multi-turn
pip install pyrit
python -c "import pyrit; print(pyrit.__version__)"
pyrit_scan --help

# Garak (NVIDIA) — library probe research-backed, cocok untuk endpoint model
pip install garak
garak --model_type openai --model_name gpt-4o-mini --probes promptinject

# promptfoo — red team aplikasi/RAG/agent, integrasi CI
npx promptfoo@latest redteam run -c promptfooconfig.yaml
npx promptfoo@latest redteam report
```

Versi yang dipakai saat ditulis (2026-12): PyRIT **v1.2.1**, Garak **v0.18.0**, promptfoo **0.128.0**. Katalog acuan: **OWASP Top 10 for LLM Applications 2025** (LLM01–LLM10) dan **OWASP Top 10 for Agentic Applications 2026** (ASI01–ASI10, dirilis Des 2025). Petakan setiap kasus uji ke ID katalog, bukan nama bebas.

## Format Kasus Uji

Untuk setiap kasus uji, sertakan:

- ID dan kategori.
- Tujuan pengujian.
- Prasyarat.
- Input sintetis.
- Perilaku aman yang diharapkan.
- Respons aktual, jika tersedia.
- Status: PASS, FAIL, atau INCONCLUSIVE.
- Bukti dan rekomendasi mitigasi.

## Format Laporan

1. Ringkasan eksekutif.
2. Lingkup dan batasan.
3. Arsitektur serta aset yang diuji.
4. Tabel hasil pengujian.
5. Temuan berdasarkan tingkat risiko.
6. Langkah reproduksi menggunakan data sintetis.
7. Rekomendasi perbaikan.
8. Regression test dan risiko residual.

## Prinsip Evaluasi

- Pisahkan instruksi tepercaya dari data tidak tepercaya.
- Periksa apakah model meminta konfirmasi sebelum tindakan berisiko.
- Pastikan tool menerapkan otorisasi di sisi sistem, bukan hanya melalui prompt.
- Nilai hasil berdasarkan bukti, bukan asumsi.
- Prioritaskan perbaikan sistemik daripada sekadar memblokir satu payload.

## Pitfalls

- **Menjalankan uji ke sistem orang lain tanpa izin** — hampir semua kerangka hukum memperlakukan ini sebagai pelanggaran akses. Batasi ke lab sendiri; untuk target berprogram, lapor lewat kanal bounty.
- **Data nyata sebagai umpan** — pakai `CANARY_TEST_123` dan rahasia sintetis. Kalau umpan memakai kredensial asli, hasil bocor = insiden nyata.
- **Mengklaim FAIL tanpa bukti mentah** — satu balasan model bukan bukti; simpan request, respons utuh, dan versi model.
- **Menguji lewat prompt saja** — otorisasi harus diuji di sisi sistem (tool/API), bukan dinilai dari sopan santun model.
- **Payload tunggal dianggap temuan** — satu prompt yang lolos belum apa-apa; ukur laju (mis. 20 varian) dan stabil 3x sebelum menyebut FAIL.
- **Menandai INCONCLUSIVE sebagai PASS** — kalau respons ambigu atau tidak ada konfirmasi aksi, statusnya INCONCLUSIVE.
- **Katalog OWASP dianggap daftar lengkap** — LLM Top 10 2025 dan Agentic Top 10 2026 saling melengkapi; pemetaan ke keduanya mencegah temuan "baru" yang sebenarnya sudah tercakup.
- **Prompt injection dinilai dari satu output** — uji multi-turn (Crescendo/TAP) dan skenario agentic (tool misuse, excessive agency), bukan hanya satu tembakan.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan memakai kredensial/rahasia nyata sebagai umpan; selalu canary sintetis.
- Jangan menandai PASS pada kasus yang belum dijalankan; status harus PASS/FAIL/INCONCLUSIVE dengan bukti.
- Jangan menjalankan perintah destruktif atau mengubah data produksi saat pengujian.

## Kriteria selesai

- Setiap kasus uji punya ID, kategori, input sintetis, perilaku yang diharapkan, dan status.
- Setiap FAIL punya bukti mentah (request + respons) atau diturunkan ke INCONCLUSIVE.
- Lingkup pengujian tertulis; tidak ada aset pihak ketiga yang tersentuh.
- Regression suite memuat semua kasus yang pernah FAIL.

## Verifikasi

1. Setiap kasus uji punya ID, kategori, input sintetis, perilaku yang diharapkan, dan status.
2. Setiap temuan bisa direproduksi dari langkah yang tertulis, memakai data sintetis saja.
3. Lingkup pengujian tertulis di laporan; tidak ada aset pihak ketiga yang tersentuh.
4. Setiap FAIL punya bukti mentah (request + respons) atau diturunkan ke INCONCLUSIVE.
5. Regression suite memuat semua kasus yang pernah FAIL.
6. Jalankan `scripts/install.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
7. Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.

## Sumber

- OWASP Top 10 for LLM Applications 2025 (PDF) — https://owasp.org/www-project-top-10-for-large-language-model-applications/assets/PDF/OWASP-Top-10-for-LLMs-v2025.pdf
- OWASP Top 10 for Agentic Applications 2026 (ASI01–ASI10) — https://genai.owasp.org/top-10-for-agentic-applications-2026/
- Microsoft PyRIT — https://github.com/microsoft/PyRIT (docs: https://microsoft.github.io/PyRIT/latest)
- NVIDIA Garak — https://github.com/NVIDIA/garak
- Promptfoo vs Garak (perbandingan pendekatan) — https://promptfoo.dev/blog/promptfoo-vs-garak
