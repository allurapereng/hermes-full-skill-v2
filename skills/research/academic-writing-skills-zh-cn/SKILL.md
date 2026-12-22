---
name: academic-writing-skills-zh-cn
description: "Use when menulis makalah akademik Mandarin sederhana."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: academic-writing-skills
tags: [research, academic-writing, zh-cn, manuscript, reviewer-response, citations]
triggers: ["tulis draf bagian metode", "perbaiki paragraf makalah Mandarin", "balas komentar reviewer", "audit sitasi docx", "susun abstrak dan judul"]
dependencies: []
metadata:
  hermes:
    category: research
---

# 学术写作技能（简体中文入口）

> 本档为 academic-writing-skills 的简体中文指引。同一功能只需选一种语言入口；指引语言不改变作者指定的稿件或交付语言。程式、schema 与英文写作范例保留原文。

Satu tugas hanya memakai **satu** pintu bahasa (`zh-cn` atau `zh-tw`), sesuai bahasa
permintaan. Panduan ini dari upstream `WenyuChiou/academic-writing-skills`
**v2.5.0** (rilis 2026-12-20); nama berkas `references/` lokal memakai pola
`bagian-*.md` + nama upstream.

## When to use

- 为学术论文建立研究定位与大纲、规划并修订相互衔接的段落，并在稿件各章节、摘要、补充材料、参考文献及审稿意见回复中，确保主张与证据保持一致。
- Menerima permintaan: "tolong perbaiki paragraf ini", "susun outline Introduction",
  "balas review komentar", "cek sitasi dan abstrak".
- 适用于具特定处理范围的起草、实质修订、校对或跨文件整合；保留作者的研究目标、术语、清晰措辞与推论界线。
- 需在 `.docx`/`.tex`/`.md` 之间同步改动（投稿包 / 修回稿件）。

**Bukan untuk:** verifikasi angka, dataset, split, atau p-value →
`research-analysis-verifier`; meringkas satu makalah → `paper-summarize`; menilai
naskah orang lain sebagai reviewer → `paper-review-zh-cn`; review bahasa Inggris →
`paper-review`; menulis/menjalankan analisis statistik → skill domain (statistik/ML);
menerjemahkan naskah (§ terjemahan) → bukan cakupan skill ini.

## 任务分流

编辑前先确认：所要求的动作（规划、起草、审查、修订、校对或认证就绪状态）；产出物范围（句子至投稿文件包），并将其与变更影响及可用验证来源分开评估；研究原型／设计与审查成熟度；使用中文件与历史参考资料；用户锁定的措辞／事实／术语／决定；以及获准编辑或仅限诊断。

| 请求处理范围 | 默认模式 | 执行内容（其余跳过） |
|---|---|---|
| 单句或单段落修改 | 零配置轻量模式 | 仅修订请求区段；检查局部语义、连贯与已引用术语；不生成配置文件 |
| 核心章节或单章编修 | 限定范围轻量模式（新草稿含蓝图） | 若跨章节起草或委派编辑则使用 `scripts/build_context_envelope.py`；不重跑全篇审查 |
| 全文或修回投稿文件包 | 受管项目＋四轮审查 | 完整对齐、跨档同步、`scripts/manuscript_check.py` 与交付前检查 |

有界限的文字工作使用 **lightweight mode**；全文整合、随附文件协调或发布认证使用 **managed-project mode**。在受管项目中进行局部工作时沿用既有脉络，切勿将段落编修扩大为全篇审查。依 [lifecycle-and-routing.md](references/lifecycle-and-routing.md) 分流检查项目。

**编辑范围 ≠ 脉络锚定范围（`Agent A → Agent B` 跨代理交接合约）：** 轻量模式限制的是*写入权限*，绝非切断*全篇架构脉络*。无论检查或修改中段章节，或由主控对话（`Agent A`）委派子代理、Plugin 或外部 CLI（`Agent B`）编修局部单元，皆须通过 `scripts/build_context_envelope.py` 建立确定性脊椎信封（或执行 `scripts/run_scoped_manuscript_pass.py`），严禁仅传递手写摘要；写入仍锁定目标单元，回传后须经 `scripts/verify_delegate_numbers.py` 与 `scripts/audit_candidate_text.py` 验收方可采纳。

受管项目模式或项目术语作业请依 [state-and-authority.md](references/state-and-authority.md) 执行：沿用既有状态，仅在持续协调确实缺乏记录时运行 `scripts/init_manuscript_state.py`（切勿为单次编辑或新回合重建），动笔前先读已确认术语，新建议应与确认选择分离，并区分设定扫描与词汇完整性。

## Langkah kerja

1. **Tetapkan mode lebih dulu** (tabel di atas). Jangan naikkan satu paragraf edit
   menjadi full-paper review; jangan turunkan permintaan "perbaiki seluruh naskah"
   menjadi revisi satu kalimat.
2. **Inventaris konteks**: baca bagian yang diminta + tetangganya, catat istilah yang
   dikunci penulis (`references/state-and-authority.md`), lalu tulis daftar klaim yang
   boleh diubah dan yang tidak.
3. **Tulis ulang sebatas bukti** — jangan tambah angka, sitasi, mekanisme, atau metrik
   yang tidak ada di berkas; klaim yang tidak didukung ditandai, bukan dikarang.
4. **Klasifikasikan perubahan** sebelum menyunting: Class A (klaim/pertanyaan/contribusi),
   Class B (data, metode, angka, gambar), Class C (metadata penulis/funding), Class D
   (ejaan/tata letak). Class A–C memaksa peninjauan ulang bagian turunan.
5. **Periksa dengan skrip, bukan perasaan** (dari `scripts/`):
   ```bash
   python scripts/manuscript_check.py --help        # doctor .docx/.tex/.md
   python scripts/audit_citations.py --help         # audit sitasi dua arah
   python scripts/build_context_envelope.py --help  # handoff Agent A → Agent B
   python scripts/verify_delegate_numbers.py --help # angka hasil delegasi
   python scripts/audit_candidate_text.py --help    # kandidat teks sebelum tulis
   ```
6. **Balas komentar reviewer** memakai `references/reviewer-response-workflow.md`:
   urutkan komentar → status → bukti → perubahan → cross-reference; jangan mengklaim
   revisi yang tidak ada di berkas.
7. **Laporkan** siap/tidak siap di baris pertama, lalu daftar perubahan per Class,
   angka/sitasi yang diverifikasi vs belum, dan pemeriksaan yang belum dijalankan.

## Edge case

- **Naskah `.docx` dengan Track Changes** → jangan menulis balik tanpa pemeriksaan
  struktur (`scripts/audit_docx_structure.py`); format yang ditimpa tidak bisa dipulihkan.
- **Berkas `references/` yang dirujuk tidak ada** → sebutkan, jangan karang isinya.
- **Permintaan hanya sebagian** (mis. "cek angka di bagian 4") → jangan jalankan
  `manuscript_check.py` penuh dan jangan ubah bagian lain.
- **Sitasi terlihat rapi tapi tidak cocok** → laporkan `unsupported`, jangan
  "perbaiki" nomor sitasi dengan kira-kira.
- **Naskah dua bahasa** → ikuti bahasa yang diminta untuk panduan, bukan bahasa naskah.

## Guardrail

- Jangan menambah temuan, sitasi, atau angka yang tidak ada di sumber yang dibaca.
- Jangan menghapus klaim penulis yang terverifikasi hanya karena terdengar lemah.
- Jangan menyebut "siap submit" bila sebagian pemeriksaan di-skip.
- Jangan memakai panduan `zh-cn` untuk naskah berbahasa Inggris; gunakan
  `academic-writing-skills`.

## Kriteria selesai

- Perubahan tercatat per Class dan cocok dengan permintaan (tanpa perluasan diam-diam).
- Skrip pemeriksaan yang relevan dijalankan; exit code dan keluarannya dilaporkan apa adanya.
- Klaim yang belum terverifikasi dan berkas yang belum diperiksa disebut eksplisit.

## Sumber

- https://github.com/WenyuChiou/academic-writing-skills — repo upstream, plugin v2.5.0
- https://github.com/WenyuChiou/academic-writing-skills/blob/main/skills/academic-writing-skills-zh-cn/SKILL.md — sumber teks 任务分流
- https://github.com/WenyuChiou/academic-writing-skills/releases/latest — tag v2.5.0, 2026-12-20
- https://github.com/WenyuChiou/ai-research-skills — katalog induk
