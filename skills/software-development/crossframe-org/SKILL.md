---
name: crossframe-org
description: "Use when diagnosing team or org failure mechanisms."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crossframe, organization, diagnosis, retrospective, feedback, pilot]
triggers:
  - "diagnosis organisasi: proyek gagal berulang, tim macet"
  - "merancang feedback write-back agar pelajaran masuk ke siklus berikutnya"
  - "mereka ulang retrospektif yang formalitas atau tidak jujur"
  - "menyusun pilot perubahan berisiko rendah untuk rantai tanggung jawab"
metadata:
  hermes:
    category: software-development
---
# Crossframe org

## When to Use

- Use when `crossframe-suite` routes an explicit CrossFrame task about teams, projects, organizations, responsibility chains, authority chains, feedback write-back, retrospectives, or repair.
- Use when an organizational failure needs mechanism candidates rather than personality judgment (proyek gagal berulang, tim tersangkut, retrospektif tidak mengubah struktur).
- Butuh keluaran berupa diagnosis memo, rencana feedback write-back, rekomendasi desain ulang retrospektif, atau rencana pilot berisiko rendah.

- Bukan untuk: evaluasi kinerja individu/personality judgment, konsultasi hukum/HR, atau analisis proyek yang bukan organisasi (code review → `code-review-and-quality`). Jangan dipakai independen tanpa panggilan CrossFrame eksplisit atau routing `crossframe-suite`.

## Alur kerja

1. Tentukan jenis keluaran: memo diagnosis organisasi, rencana feedback write-back, rekomendasi desain ulang retrospektif, rencana pilot berisiko rendah, atau kombinasi; lihat `templates/output-selector.md`.
2. Baca `../crossframe/SKILL.md` dan `../crossframe/references/read-routing-map.md` untuk menentukan protocol/worksheet/concept card yang wajib dimuat.
3. Baca `references/org-routing-map.md` untuk memilih protocol khusus org dan material pendukung.
4. Pilih protocol: proyek gagal → `protocols/org-diagnostic-protocol.md`; feedback tidak mengubah struktur → `protocols/feedback-writeback-protocol.md`; retrospektif formalitas → `protocols/retrospective-redesign-protocol.md`; butuh rencana aksi → `protocols/low-risk-pilot-protocol.md`.
5. Muat referensi yang relevan: `responsibility-authorization-chain.md`, `middle-manager-depletion.md`, `org-failure-signals.md`, `anti-chicken-soup-guardrails.md`.
6. Bila memakai konsep CrossFrame berisiko tinggi, lakukan concept-fidelity check dengan worksheet dari `../crossframe/worksheets/`.
7. Susun intake internal (fakta, sumber, batas) lalu tulis keluaran dengan template di `templates/`; jangan tampilkan seluruh worksheet internal kecuali diminta.

## Perintah nyata

```sh
# pilih protocol dan template yang cocok
rg -n "proyek gagal|retrospektif|feedback|pilot" protocols/ references/org-routing-map.md
ls templates/
sed -n '1,80p' protocols/org-diagnostic-protocol.md
sed -n '1,60p' templates/org-diagnostic-memo.md
```

```sh
# jalankan smoke-test lokal bila ada
sed -n '1,120p' evals/crossframe-org-smoke-tests.md
```

## Aturan kerja

- Do not use independently unless the user explicitly names this sibling skill.
- The skill body is intentionally Chinese-canonical; English metadata is for discovery and does not replace the original Chinese terms.
- Use only after explicit CrossFrame invocation or `crossframe-suite` routing; do not apply it as a generic default reasoning layer.
- It structures analysis, drafting, and review, but does not replace source verification, domain expertise, or legal, medical, or financial judgment.
- 所有组织解释均为可证伪的机制候选，不能仅凭单方叙述确认动机、人格或病理。
- 组织材料可能包含员工个人信息、申诉和商业秘密；最小化引用，匿名化并明确存储/共享授权。
- 输出方案不等于执行授权；不得自行联系员工、公开诊断、修改绩效/权限/流程或实施人事处置。
- 依赖的 sibling skill 不可用时，明确缺失并降档，不得宣称已完成联读或源锚点检查。

## Jebakan

- Memanggil skill ini tanpa routing `crossframe-suite` membuat output kehilangan gerbang fakta/kuasa; mulai dari suite.
- Nama file protocol bisa berbeda antar rilis upstream — cek `ls protocols/` sebelum menjalankan.
- Jangan berhenti di "siapa yang salah": tiap temuan harus punya mekanisme kandidat yang bisa difalsifikasi dan cara ujinya.
- Template output bukan lembar kerja internal; jangan tempel seluruh intake atau data pribadi.
- Pilot harus punya stop-condition (lihat `templates/stop-condition-card.md`); tanpa itu rekomendasi belum lengkap.

## Verifikasi

- Jalankan ulang pencarian/penyusunan 2×; daftar protocol/template yang dipilih harus sama.
- Cocokkan keluaran dengan template: ada sumber fakta, mekanisme kandidat, batas, dan (bila relevan) stop-condition.
- Uji satu kasus dengan narasi satu pihak saja: output harus menandai klaim belum terverifikasi, bukan mengulanginya sebagai fakta.

## Rujukan

- references/org-routing-map.md
- references/responsibility-authorization-chain.md
- references/middle-manager-depletion.md
- references/org-failure-signals.md
- references/anti-chicken-soup-guardrails.md
- references/asli.md
- protocols/, templates/, examples/, evals/

## Sumber

- https://github.com/sickn33/antigravity-awesome-skills/tree/main/skills/crossframe-org
- https://github.com/sickn33/antigravity-awesome-skills/tree/main/skills/crossframe-suite
- https://github.com/sickn33/antigravity-awesome-skills/blob/main/skills/crossframe-org/references/org-routing-map.md
