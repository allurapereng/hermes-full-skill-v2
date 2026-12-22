---
name: crossframe-critical
description: "Use when writing Chinese structural critique essays."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crossframe, critique, chinese, essay, structure]
triggers: ["crossframe-critical", "$crossframe-critical", "批判底稿", "结构批判 长文", "critique matrix article plan"]
dependencies: ["../crossframe/SKILL.md", "references/critical-matrix.md", "references/example-and-evidence-rules.md"]
metadata:
  hermes:
    category: software-development
    related_skills: ["crossframe-suite", "crossframe-essay", "crossframe-org", "crossframe-critical"]
---

# Crossframe critical

## When to use

- Pengguna secara eksplisit memanggil `crossframe-critical`, `$crossframe-critical`, atau meminta pengujian skill critique paralel ini.
- Tugas berupa dossier kritik struktural berbahasa Mandarin, matriks kritik, rencana artikel, atau esai kritik panjang.
- Pengguna sudah punya objek/fakta dasar dan ingin rantai biaya-manfaat, distribusi kuasa, mekanisme reproduksi, serta kondisi gugur dianalisis.
- **Bukan untuk:** rute default `crossframe-suite` (jangan disisipkan otomatis); esai opini umum tanpa struktur CrossFrame; verifikasi sumber, opini hukum/medis/finansial, atau serangan pribadi.

## Alur

- `../crossframe/SKILL.md`
- `../crossframe/references/read-routing-map.md`
- `protocols/critical-article-protocol.md`
- `references/critical-matrix.md`
- `references/example-and-evidence-rules.md`
- 若涉及真实公共对象、最新事实、机构、平台、政策、人物、公司、数据、AI/过程性产物或强判断，读取 `../crossframe/references/source-ledger-workflow.md` 并建立来源台账。
- `templates/critical-output-template.md`
- Build the CrossFrame base: object, fact boundary, scale window, mechanism candidates, judgment grade, and evidence gaps.
- Apply the critical matrix: cost chain, benefit chain, power/resource distribution, concept concealment, reproduction mechanism, weak signals, and counterconditions.
- Plan the article: central thesis, reader position, examples, section sequence, word allocation, and ending aftertaste.
- Write the full essay from the dossier. Default body length is 1800-2800 Chinese characters unless the user overrides it.
- Run a final boundary check: no personality judgment, no hat-labeling, no conspiracy claim, no unverified strong judgment, no slogan replacing analysis.

## Aturan kerja

- Use only when the user explicitly names `crossframe-critical`, `$crossframe-critical`, or asks to test this critical parallel skill.
- Do not include it in the default `crossframe-suite` route.
- The skill body is intentionally Chinese-canonical; English metadata is for discovery and does not replace the original Chinese terms.
- Use only after explicit `crossframe-critical` invocation; do not add it to default `crossframe-suite` routing.
- It structures analysis, drafting, and review, but does not replace source verification, domain expertise, or legal, medical, or financial judgment.
- Start from CrossFrame structure, then become critical; do not begin from indignation and decorate it with structure words.
- Critique mechanisms, interests, rhetoric, institutions, and responsibility chains; do not turn structural critique into personal condemnation.
- Use at least two concrete examples in the essay body unless the user provides a single narrowly bounded case and asks not to expand.
- Include at least one countercondition, evidence gap, or withdrawal condition.
- Do not use Marxist terms as prestige vocabulary. If a term cannot be translated into who pays, who benefits, what is hidden, and how the condition repeats, remove it.

## Perintah nyata

```bash
# baca basis dan protokol sebelum menulis
sed -n '1,200p' ../crossframe/SKILL.md
cat references/critical-matrix.md references/example-and-evidence-rules.md

# cek panjang naskah (target 1800-2800 karakter Mandarin)
wc -m 批判底稿.md 正文.md

# cek penanda bagian wajib
grep -nE "^(#|##|###) |条件|反例|证据缺口|代价链|收益链" 正文.md
```

Struktur keluaran yang dipakai (bukan perintah CLI):
- `# 批判底稿` — objek, batas fakta, jendela skala, kandidat mekanisme, tingkat penilaian, celah bukti.
- `# 篇章方案` — tesis pusat, posisi pembaca, contoh, urutan bagian, alokasi kata, setelah rasa akhir.
- `# 正文` — esai lengkap.

## Jebakan

- Jangan merutekan ke skill ini dari `crossframe-suite` tanpa panggilan eksplisit pengguna.
- Jangan mulai dari kemarahan lalu menempelkan istilah struktur; mulai dari basis CrossFrame.
- Kritik mekanisme, kepentingan, retorika, institusi, dan rantai tanggung jawab — bukan penghakiman pribadi.
- Minimal dua contoh konkret, kecuali pengguna memberi satu kasus sempit dan melarang perluasan.
- Wajib ada minimal satu kondisi gugur, celah bukti, atau syarat penarikan.
- Jangan memakai istilah Marxis sebagai kosakata prestise; uji dengan "siapa membayar, siapa untung, apa yang disembunyikan, bagaimana kondisi berulang".
- Untuk objek publik/fakta terbaru, buat source ledger dulu; jangan mengarang kutipan atau angka.
- Skill ini menyusun argumen, bukan menggantikan verifikasi sumber atau penilaian domain.

## Verifikasi

- Jalankan `wc -m` pada esai; default harus 1800-2800 karakter Mandarin dan dilaporkan bila pengguna meminta panjang lain.
- Grep memastikan ada minimal: satu tesis, dua contoh, satu kondisi gugur/celah bukti, dan tanpa label pribadi.
- Periksa setiap klaim kuat memiliki sumber di source ledger atau ditandai sebagai hipotesis.
- Uji negatif: masukan berupa serangan pribadi tanpa mekanisme harus ditolak/direvisi, bukan diperkuat.

## Rujukan

- references/asli.md
- references/critical-matrix.md
- references/example-and-evidence-rules.md

## Sumber

- https://onlinelibrary.wiley.com/doi/10.1111/scs.13194 — panduan Critical Discourse Analysis (Fairclough) untuk analisis teks dan konteks.
- https://bpb-ap-se2.wpmucdn.com/thinkspace.csu.edu.au/dist/c/3891/files/2020/10/Huckin-1997.pdf — Critical Discourse Analysis: analisis berorientasi konteks dan kekuasaan.
- https://youmind.com/zh-CN/skills/critical-writing-ibac-framework-rQbEPK5h7vmooZ — kerangka IBAC (isu, big premise, assumption, conclusion) untuk menajamkan tulisan kritis.
- https://goltc.org/publications/critical-discourse-analysis-cda — ringkasan metode CDA dan penerapannya.
