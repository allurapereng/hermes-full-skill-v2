# Conso Daily Pinger v2.0 Prompt System Reference

Live install: `/root/conso-pinger/` (background.js, popup.js, popup.html, manifest.json)

## Prompt Pool v2.0 (50 prompts, 10 follow-ups)

**Structure:**
- 15 AI/ML (MoE, CoT distillation, DPO, LoRA, quantization, RAG, agent framework, edge AI...)
- 15 Blockchain/Kripto (zk-SNARKs, rollups, MEV, account abstraction, intents, LSD...)
- 10 DevTools (Rust, WebAssembly, edge computing, GitOps, observability, serverless...)
- 5 Hardware/Chip (TPU, quantum computing, solid-state battery, AR/VR, autonomous vehicles...)
- 5 Tech Campuran (neuromorphic, federated learning, confidential computing, zero trust, DNA storage...)

**Follow-up v2.0 (10 variants):**
1. Data nyata: benchmark, throughput, latency, perbandingan tabel
2. Implementasi nyata: contoh kode, konfigurasi, output
3. Perbandingan pendekatan: tabel kelebihan/kekurangan
4. Batasan adopsi dunia nyata: regulasi, infrastruktur, kasus sukses/gagal
5. Proyeksi masa depan: 2-5 tahun, breakthrough yang diperlukan
6. Studi kasus spesifik: proyek/perusahaan, motivasi, arsitektur, hasil
7. Eksperimen mental: variabel ±20%, best/worst case
8. Keamanan: risiko potensial, serangan, mitigasi
9. Perdebatan teknis: dua sisi, referensi paper, sintesis seimbang
10. Rekomendasi praktis: sumber belajar, langkah pertama seminggu

## Anti-Repeat

`chrome.storage.local.recentPrompts` tracks last 12 used indices. Pick from available
first, fall back to full pool when exhausted.

## ZAP Economics

From Conso bridge reverse-engineering (`Ds()` function):
- `zap ≈ (inputTok+outputTok)/1M × pricePerM(token) × quality × modelMult`
- Non-image attachments TRIPLED
- modelMult: flash/mini/haiku = 0.25-0.3, instant/sonnet = 0.4-0.6,
  thinking/opus = 0.6-0.7, fable = 1.4 (≈5× flash)
- **Highest-leverage move:** switch model selector in each tab to priciest tier
  BEFORE round — pinger types into whatever model is active

## Key Fixes in v2.0 vs v1.x

| v1.x Problem | v2.0 Fix |
|-------------|----------|
| Prompt sawit/batako (low ZAP) | 50 tech prompts designed for long technical answers |
| Follow-up generik | 10 follow-ups forcing data/tables/code/comparisons |
| Quick repeat | Track 12 recent, avoid reuse |
| Monotonous daily | 50 distinct topics across AI/ML/blockchain/dev/hardware |

## Operator Preference

"Promptnya setiap hari itu monoton banget gimana ya?" → diversify across domains,
force artifact output (tables, code, comparisons), track used prompts to avoid
repetition within short windows.
