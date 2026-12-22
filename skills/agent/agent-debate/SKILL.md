---
name: agent-debate
description: "Use when two plausible options need adversarial debate."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: agent-collab-skills
tags: [agent, debate, decision, adversarial-review, multi-agent]
triggers: ["two plausible options decision", "adversarial review of a trade-off", "decision debate evidence packet", "red team blue team decision", "bounded debate round cap"]
dependencies: ["dua reviewer lane paralel", "model tier kuat", "akses read-only ke bukti"]
metadata:
  hermes:
    category: agent
    related_skills: ["agent-context-budget", "agent-task-splitter", "agent-acceptance-gate"]
---

# agent-debate

> Protokol debat berbatas untuk satu keputusan: bursa bukti terlihat, tidak menang lewat suara mayoritas, dan tidak mengizinkan implementasi. Referensi lengkap: `references/debate_protocol.md`.

## When to use

- Dua opsi sama-sama masuk akal dan berbeda secara material (pilih A vs B), keputusannya konsekuensial, dan ada bukti yang bisa menguatkan atau memfalsifikasi tiap sisi.
- Pengguna minta "debatkan dulu", "adversarial review", atau "uji keputusan ini dari dua sisi" sebelum memutuskan.
- Perubahan arsitektur/skema/migrasi yang salah pilihnya mahal untuk dibalik.
- **Bukan untuk:** pertanyaan faktual yang bisa dicek langsung, preferensi penamaan, keputusan yang sudah diambil manusia berwenang, atau implementasi kode (pakai `claude-code`/`codex` setelah keputusan).

## Protokol

1. **Satu paket bukti** untuk kedua reviewer: keputusan + pemilik, dua posisi sebagai pernyataan teruji, path bukti bersama, kriteria penilaian, batas ronde. Template: [references/debate_protocol.md](references/debate_protocol.md).
2. **Dua lane `reviewer` paralel**, satu posisi per lane, model tier kuat, read-only, paket identik. Tiap reviewer membela bentuk terkuat posisinya dan mengutip bukti.
3. **Batas ronde ditetapkan sebelum mulai** dan dipatuhi. Ronde bantahan (bila batas mengizinkan) menjawab poin terkuat lawan. Dalam mode harness, `max_cycles` kebijakan adalah batasnya; evaluasi kebijakan sebelum spawn reviewer.
4. Reviewer yang berubah kesimpulan mengatakannya terang-terangan; jangan mensimulasikan ketidaksepakatan.

## Langkah kerja

1. Tulis paket bukti (template di referensi) — satu berkas, dibaca semua pihak.
2. Tetapkan ronde maksimum dan tulis di paket, mis. `round_cap: 2`.
3. Spawn dua reviewer paralel; minta tiap reviewer menyertakan: klaim, bukti, asumsi, dan apa yang bisa membatalkan posisinya.
4. Kumpulkan keluaran; catat reviewer yang gagal/kosong sebagai "hilang", jangan diisi karangan.
5. Sintesis (primary agent atau `synthesizer` tanpa tool pencarian):
   - fakta yang disepakati + bukti;
   - klaim diperdebatkan + bukti masing-masing sisi;
   - keluaran reviewer yang hilang;
   - rekomendasi, tingkat ketidakpastian, dan temuan apa yang akan mengubahnya;
   - keputusan manusia yang tertunda: setujui, tolak, atau revisi.
6. Tidak ada implementasi/perubahan memori kanonik sampai manusia memutuskan. Bila hasil layak disimpan, tulis proposal memori seperti di `agent-context-budget`.

## Contoh

```text
## Decision
Pakai antrean Postgres atau Redis Streams untuk job worker? (pemilik: <nama>)

## Alternatives
- Position A: Postgres (LISTEN/NOTIFY + SKIP LOCKED) cukup untuk <10k job/hari.
- Position B: Redis Streams lebih murah untuk throughput >50k/hari.

## Shared evidence
- benchmarks/queue-2026-12.md · arsitektur saat ini: docs/adr-004.md

## Round cap
2
```

Keluaran sintesis: "Rekomendasi A, keyakinan sedang; berubah bila p95 job/hari tembus 30k atau kebutuhan replay >7 hari."

## Edge case

- Reviewer tidak bisa mengubah pendapat walau bukti berat sebelah → laporkan apa adanya, jangan paksa konsensus.
- Bukti hanya dimiliki satu sisi → masukkan ke "bukti hilang"; jangan menilai.
- Pertanyaan sebenarnya faktual → hentikan debat, arahkan ke pengecekan langsung.
- Dua reviewer memakai model sama → sebutkan risiko korelasi; sintesis tetap memisahkan klaim.
- Batas ronde terlampaui karena loop → hentikan dan sintesis dari apa yang ada.

## Kriteria selesai

- Paket bukti identik untuk kedua sisi, batas ronde tercatat.
- Sintesis memuat fakta sepakat, klaim berselisih, bukti hilang, rekomendasi + ketidakpastian.
- Tidak ada perubahan kode/memori kanonik; keputusan manusia tetap terbuka.

## Sumber

- https://raw.githubusercontent.com/elliot-rosen/adversarial-review/main/skills/adversarial-review/SKILL.md
- https://github.com/gumbel-ai/agent-debate
- https://github.com/agent-sh/debate
- https://agentarea.ai/skills/wenyuchiou-agent-collab-skills-skills-agent-debate
