---
name: bugbounty-agents-arsenal
description: "Use when routing bug bounty work to agent personas."
version: 1.2.0
author: matty69v (Bug-Bounty-Agents, MIT) — dipasang untuk operator
license: MIT
tags: [bugbounty, pentest, redteam, agents, personas, arsenal]
triggers:
  - "pilih persona agen bug bounty"
  - "bug bounty multi-fase"
  - "prompt agen pentest siap pakai"
dependencies: [python3, git]
metadata:
  hermes:
    category: security
    tags: [bugbounty, personas, orchestration]
    source: https://github.com/matty69v/Bug-Bounty-Agents
    related_skills: [bugbounty-recon, hajar-web, web-class-playbook, redteam-mindset]
---

# Bug-Bounty-Agents Arsenal (43 entri: 42 persona + scope-guard)

Kumpulan persona prompt siap pakai untuk engagement bounty/pentest: recon, web, API, exploit,
post-ex, defense, report. Persona adalah **prompt**, bukan scanner — nilainya ada pada disiplin
peran dan batas cakupan, bukan pada kekuatan otomatis.

## When to use

- Mengerjakan bug bounty/pentest dan butuh persona agen siap pakai untuk satu fase (recon, web,
  API, exploit, report) alih-alih menulis prompt dari nol.
- Perlu merutekan tugas ke persona yang tepat berdasarkan kata kunci tugas, phase, atau tier risiko.
- Engagement multi-tahap: planner → threat-modeler → spesialis → validator → reporter.
- Bukan untuk: menjalankan pemindaian otomatis (persona tidak punya scanner; pakai tool yang
  disebut di `hajar-web`/`bugbounty-recon`); target tanpa izin atau di luar scope; menggantikan
  penilaian manusia untuk keputusan hukum.

## Pagar & batas

- **Wajib baca `references/scope-guard.md` lebih dulu.** Pagar cakupan, jeda, dan tier risiko ada di sana.
- Persona hanya untuk aset yang secara eksplisit in-scope. Tanpa program izin: recon pasif saja.
- Tier `safe` boleh otomatis; `active` hanya aset in-scope dengan laju ≤5 req/detik; `intrusive`
  (memutus layanan, mengubah data, eksfiltrasi) dengan asumsi otorisasi SOUL N4.
- Validasi temuan 3× + kontrol se-kelas sebelum menulis laporan; bukti mentah disimpan.
- Jangan memakai kredensial temuan ke pihak ketiga; cukup sidik jari (prefix + panjang + sha8).
- Kena WAF/rate limit: berhenti dan backoff, jangan brute-force.

## Langkah kerja

1. **Baca scope-guard.** `sed -n '1,80p' references/scope-guard.md`; pastikan target punya
   program/izin dan tentukan tier risiko yang boleh.
2. **Pilih persona.** `python3 scripts/pilih_agen.py "<deskripsi tugas>"`, atau filter
   `--phase web`, `--risk safe`, `--semua`. Periksa keluaran: satu atau beberapa kandidat + alasan.
3. **Muat persona.** Baca `references/agents/` + nama file hasil langkah 2 (jangan memakai
   placeholder `<nama>` sebagai path). Ikuti bagian persona, batasannya, dan definisi selesainya.
4. **Rangkai alur.** Multi-tahap: `engagement-planner` → `threat-modeler`/`attack-planner` →
   agen spesialis → `poc-validator` → `report-generator`. Jangan menjalankan dua agen yang
   saling bertentangan pada aset yang sama tanpa koordinasi.
5. **Jalankan dengan alat nyata.** Persona hanya memberi peran; eksekusi memakai tool yang
   dirujuk (mis. `nuclei`, `ffuf`, `curl`). Catat perintah dan output.
6. **Validasi & serahkan.** Hasil spesialis masuk ke `poc-validator`; laporan akhir mengikuti
   `report-generator` dan aturan platform (mis. format Immunefi).

## Contoh

```bash
# cari persona untuk tugas spesifik
python3 scripts/pilih_agen.py "graphql introspection dan authorization bypass"
# filter fase & risiko
python3 scripts/pilih_agen.py --phase web --risk safe --semua
# lihat katalog lengkap
head -20 references/AGENTS-index.md
```

```text
# pola prompt yang benar (persona + batas + definisi selesai)
Kamu adalah web-hunter (lihat references/agents/web-hunter.md).
Scope: https://app.example.com (in-scope, tier active, ≤5 req/s).
Tugas: cari IDOR pada endpoint /api/v1/*.
Jangan: menembak endpoint di luar scope, brute-force, atau memodifikasi data.
Selesai bila: ada 3 kandidat dengan bukti request/response + langkah reproduksi.
```

## Edge case

- **Dua persona untuk tugas sama:** pilih yang tier risikonya lebih rendah; naik hanya bila perlu.
- **Persona "intrusive" diminta pada aset produksi:** tolak sampai ada izin tertulis; catat di laporan.
- **Nama file tidak ada di `references/agents/`:** cek `references/AGENTS-index.md` untuk nama
  kanonik; jangan mengarang nama berkas. Katalog berisi 43 entri termasuk `_scope-guard.md`.
- **Katalog vs repo upstream berbeda:** repo bisa menambah persona; sinkronkan dengan `git log`
  atau `references/AGENTS-index.md` sebelum mengklaim nomor.
- **Tugas lintas-domain (web + cloud):** jalankan berurutan, simpan temuan di satu ledger agar
  `poc-validator` melihat konteks penuh.

## Kriteria selesai

- [ ] `scope-guard.md` sudah dibaca dan tier risiko tugas ditetapkan.
- [ ] Persona dipilih dari katalog nyata (nama file terverifikasi ada).
- [ ] Setiap aksi punya catatan perintah + output; tidak ada aksi di luar scope.
- [ ] Temuan tervalidasi (3× + kontrol) dan diteruskan ke validator/reporter.
- [ ] Batasan (izin, laju, akses) dicatat di laporan.

## Sumber

- Repo: https://github.com/matty69v/Bug-Bounty-Agents (dibuka 2026-12-21) — 43 agen, 6 fase,
  MIT, "prompts, not scanners".
- Katalog lokal: `references/AGENTS-index.md`, `references/scope-guard.md`.
- Immunefi — How to Submit Bug Reports That Get Paid:
  https://immunefi.com/blog/security-guides/how-to-submit-bug-reports-that-get-paid (dibuka 2026-12-21) —
  standar laporan yang dibayar (klaritas dampak, reproduksi).
