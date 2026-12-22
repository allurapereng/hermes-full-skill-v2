---
name: redteam-mindset
description: 'Use when red-team scope decisions diverge from pentest.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [red-team, adversary-emulation, engagement, scope, roe]
triggers:
  - "engagement scope says red team / assume breach / TIBER-style"
  - "tempted to drop a finding after one failed reproduction"
  - "blocker hit: captcha, rate limit, WAF, lockout"
  - "found a bug on app A, sister apps B-D untested"
dependencies: [mid-engagement-ir-detection, evidence-hygiene, redteam-report-template]
metadata:
  hermes:
    category: business
---

# Red Team Mindset — keputusan yang membedakan engagement

## When to use

Trigger when:

- Engagement scope says "red team", "adversary emulation", "assume breach", "TIBER-style".
- You're tempted to retract a finding because reproducibility failed once.
- You're tempted to call a defense "working as intended" instead of probing further.
- You hit a blocker (captcha, rate limit, WAF, CA-block, lockout) and consider stopping.
- You're about to spend time on IDOR/CSRF/XSS instead of access-yielding bugs.
- You found a vuln on app A and there are sister apps B, C, D you haven't touched.

Bukan untuk: program bug bounty (aturan scope dan reward beda — pakai `bug-bounty`), WAPT/PCI
(OWASP-aligned), audit kepatuhan murni, atau menulis dokumen serah-terima klien
(pakai `redteam-report-template`). Skill ini soal keputusan, bukan teknik serangan.

## The one-line summary

**Red team scope = "gain access, prove impact". Bug bounty / WAPT scope = "find a bug, write a report".**
These produce DIFFERENT decisions at every blocker. Internalize the difference before starting.

| Mode | Pertanyaan yang dijawab | Ukuran sukses | Blocker berarti |
|---|---|---|---|
| Red team / adversary emulation | Apakah kontrol bisa ditembus dan dibuktikan? | akses nyata + impact narration | ganti vektor, jangan ganti target |
| Penetration test | Permukaan apa yang rapuh dalam ruang lingkup? | cakupan luas + temuan | catat, lanjut ke aset lain |
| Bug bounty | Ada bug dalam policy program? | laporan diterima triager | berhenti bila di luar policy |

TIBER-EU mendefinisikan red team sebagai *threat intelligence-led ethical red-teaming*:
tiga pihak (otoritas, entitas sasaran, penyedia TI + penguji) melakukan serangan siber
terkendali untuk menguji ketahanan. Artinya threat profile dan tujuan uji ditetapkan
sebelum eksekusi, bukan ditemukan sambil jalan.

## Langkah kerja

1. **Tetapkan tujuan** yang bisa diuji: Protect · Detect · Respond · Restore. Minimal satu,
   dan verifikasi aset/infrastruktur target lebih dulu.
2. **Kunci ROE** sebelum tes pertama: communication plan, deconfliction process, entry
   point/method, scope, goals, target restrictions, dan persetujuan infrastruktur.
3. **Bangun threat profile** (aktivitas jaringan/host, IOC) dan threat infrastructure
   per tier: IPs, systems, redirectors, PPS.
4. **Siapkan repositori data collection** — satu tempat untuk log, screenshot, perubahan sistem.
   ```bash
   mkdir -p engagement_log/{logs,shots,changes}
   date -u +%FT%TZ >> engagement_log/journal.md
   ```
5. **Eksekusi**: roll-up harian (log + screenshot + system changes), SITREP internal 1-2×/hari,
   update attack diagram secara real-time.
6. **Closeout**: roll up data, roll back system changes, validasi data terkumpul, tech review
   (tech-on-tech), executive brief.
7. **Report**: draft attack narrative, observation/findings, finalisasi diagram, finalisasi laporan.
8. **Sister-app sweep** untuk setiap temuan yang berbagi infrastruktur/backend.

Kerjakan langkah 1-4 dalam satu sesi; state (`engagement_log/`) harus bisa dibaca sesi berikutnya.

## Mindset correction #6 — Real-time IR observation is a finding

When the client SOC patches mid-engagement (you observe a vulnerability disappear during your test):

- **Treat it as evidence**, not as a failure.
- **Capture timestamps** before and after the change.
- **Document as positive operational finding** — "client SOC detected and mitigated within X minutes;
  mitigation deployed at WAF/code level".
- **Verify the mitigation depth** — WAF rule (bypassable) vs code fix (real).
- **The original PoC remains the vulnerability finding** — patching doesn't erase it.

## Mindset correction #9 — Time is the constraint, not skill

A real adversary has months. You have an engagement window (weeks). Decisions:

- **Don't pre-judge feasibility** — if a dumper would take 6 hours, run it overnight; deliver partial
  results in the morning.
- **Parallelize.** Run multi-target tests concurrently. Burn CPU, not wall-clock.
- **State persistence.** Engagements span multiple sessions. State files (`engagement_log/`) make
  Wednesday's work usable on Friday.
- **Background long-running jobs** — kick them off, set monitors for events, do other work in parallel.
- **Don't repeat yourself** — if you tested target X with payload Y on Tuesday, Wednesday you should
  know that without re-testing.

## During-engagement checklist

Every 30 minutes ask:

- [ ] Am I making progress, or stuck?
- [ ] Have I logged the last test result to the engagement journal?
- [ ] Is the IP I'm testing from logged?
- [ ] If I confirmed a vuln: have I tested sister apps with same backend?
- [ ] If I hit a blocker: did I try the next vector in the decision tree?
- [ ] If I'm tempted to "stop" — am I sure scope is exhausted, or am I just tired?

## Post-engagement checklist

Before declaring done:

- [ ] All findings have at least 2 cross-technique confirmations
- [ ] Each finding's PoC is reproducible in <5 minutes by another tester
- [ ] Original PoC artifacts (screenshots, request/response, timing samples) preserved
- [ ] Mid-engagement IR observations documented as findings (positive ops)
- [ ] Active-attacker observations documented (lockout differentials, etc.)
- [ ] Sister-app sweep complete for every shared-infra finding
- [ ] State files preserved for future engagement
- [ ] Tooling gaps logged (what would have changed outcomes)

## Jebakan / pitfalls

- **Menarik temuan karena sekali gagal repro.** Ulangi dengan kondisi yang sama (cookie, IP, timing);
  gagal repro = data tentang reliabilitas, bukan izin menghapus.
- **Menghentikan sweep setelah satu app.** Backend bersama berarti satu perbaikan = semua tertutup;
  satu temuan di A harus diuji di B/C/D.
- **Blocker dianggap akhir.** Captcha/rate-limit/WAF/lockout adalah sinyal untuk pindah vektor
  (header, endpoint, sumber IP), bukan alasan menutup sesi.
- **Menyebut kontrol "working as intended"** tanpa menguji kedalaman mitigasi (WAF vs fix kode).
- **Salah mode.** Menilai red-team dengan rubrik bug bounty (severity platform, duplikat) akan
  memangkas temuan yang justru membuktikan impact.

## Guardrail

- Jangan pernah menyerang aset di luar ROE/scope tertulis; target restrictions mengikat.
- Jangan roll back perubahan sistem tanpa catatan; perubahan yang tertinggal merusak klien.
- Jangan menulis "sudah diteliti" tanpa URL sumber di laporan (pakai `## Sumber`).
- Jangan pakai data nyata klien di luar engagement atau setelah periode retensi.

## Kriteria selesai

- [ ] Setiap temuan punya ≥2 konfirmasi lintas-teknik dan PoC <5 menit
- [ ] Attack narrative + diagram final ada di laporan
- [ ] Sister-app sweep tercatat untuk semua temuan shared-infra
- [ ] Rollback dan validasi data selesai; state tersimpan

## Bridge to neighboring skills

After internalizing this mindset, layer the technique-specific skills:

- `m365-entra-attack` — M365 credential attack chain
- `mid-engagement-ir-detection` — turning client SOC patches into findings
- `hunt-sqli` — SQL injection across techniques
- `hunt-rce` — RCE across vectors
- `bug-bounty` — for distinguishing red-team vs bb scope when working dual-track
- `redteam-report-template` — format deliverable klien setelah engagement

This skill is the operational discipline; those are the techniques.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://redteam.guide/docs/checklists/red-team-checklist/ — ROE, goals Protect/Detect/Respond/Restore, threat infrastructure per tier, roll-up harian, closeout.
- https://www.ecb.europa.eu/paym/cyber-resilience/tiber-eu/html/index.en.html — definisi TIBER-EU dan peran tiga pihak.
- https://red-cell.app/blog/red-team-vs-penetration-test-vs-bug-bounty — tiga mode berbeda dan pertanyaan yang dijawab masing-masing.

## Rujukan lanjutan

- `references/mindset-correction-4-aggressive-default-not-.md`
- `references/mindset-correction-1-the-blocker-is-data-not.md`
- `references/mindset-correction-2-sister-app-pattern-reco.md`
- `references/mindset-correction-7-multi-technique-cross-v.md`
- `references/anti-patterns-to-flag-immediately.md`
- `references/mindset-correction-8-engagement-journal-disc.md`
- `references/detail-references.md`
- `references/pre-engagement-checklist.md`
