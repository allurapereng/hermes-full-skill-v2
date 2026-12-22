---
name: academic-writing-skills-zh-tw
description: "Use when menyusun 學術論文 tradisional: 大綱, paragraf."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: academic-writing-skills
tags: [research, academic-writing, zh-tw, manuscript, reviewer-response, citations]
triggers: ["tulis draf bahagian kaedah", "perbaiki paragraf makalah 繁體", "balas komen reviewer", "audit sitasi docx", "susun abstrak dan tajuk"]
dependencies: []
metadata:
  hermes:
    category: research
---

# 學術寫作技能（繁體中文入口）

> 本檔為 academic-writing-skills 的繁體中文指引。同一功能只需選一種語言入口；指引語言不改變作者指定的稿件或交付語言。程式、schema 與英文寫作範例保留原文。

Satu tugas hanya memakai **satu** pintu bahasa (`zh-tw` atau `zh-cn`), sesuai bahasa
permintaan. Panduan ini dari upstream `WenyuChiou/academic-writing-skills`
**v2.5.0** (rilis 2026-12-20); nama berkas `references/` lokal memakai pola
`bagian-*.md` + nama upstream.

## When to use

- 為學術論文建立研究定位與大綱、規劃並修訂相互銜接的段落，並在稿件各章節、摘要、補充資料、參考文獻及審稿意見回覆中，確保主張與證據保持一致。
- Menerima permintaan: "tolong perbaiki paragraf ini", "susun outline Introduction", "balas komen reviewer", "cek sitasi dan abstrak".
- 適用於具特定處理範圍的起草、實質修訂、校對或跨檔案整合；保留作者的研究目標、術語、清晰措辭與推論界線。
- 需在 `.docx`/`.tex`/`.md` 之間同步改動（投稿包 / 修回稿件）。

**Bukan untuk:** verifikasi angka, dataset, split, atau p-value →
`research-analysis-verifier`; meringkas satu makalah → `paper-summarize`; menilai
naskah orang lain sebagai reviewer → `paper-review-zh-tw`; review bahasa Inggris →
`paper-review`; menulis/menjalankan analisis statistik → skill domain (statistik/ML);
menerjemahkan naskah (§ terjemahan) → bukan cakupan skill ini.

## 任務分流

編輯前先確認：所要求的動作（規劃、起草、審查、修訂、校對或認證就緒狀態）；產出物範圍（句子至投稿文件包），並將其與變更影響及可用驗證來源分開評估；研究原型／設計與審查成熟度；使用中檔案與歷史參考資料；使用者鎖定的措辭／事實／術語／決定；以及獲准編輯或僅限診斷。

| 請求處理範圍 | 預設模式 | 執行內容（其餘跳過） |
|---|---|---|
| 單句或單段落修改 | 零設定輕量模式 | 僅修訂要求區段；檢查局部語意、連貫與已引用術語；不產生設定檔 |
| 核心章節或單章編修 | 限定範圍輕量模式（新草稿含藍圖） | 若跨章節起草或委派編輯則使用 `scripts/build_context_envelope.py`；不重跑全篇審查 |
| 全文或修回投稿文件包 | 受管專案＋四輪審查 | 完整對齊、跨檔同步、`scripts/manuscript_check.py` 與交付前檢查 |

有界限的文字工作使用 **lightweight mode**；全文整合、隨附檔協調或發布認證使用 **managed-project mode**。在受管專案中進行局部工作時沿用既有脈絡，切勿將段落編修擴大為全篇審查。依 [lifecycle-and-routing.md](references/lifecycle-and-routing.md) 分流檢查項目。

**編輯範圍 ≠ 脈絡錨定範圍（`Agent A → Agent B` 跨代理交接合約）：** 輕量模式限制的是*寫入權限*，絕非切斷*全篇架構脈絡*。無論檢查或修改中段章節，或由主控對話（`Agent A`）委派子代理、Plugin 或外部 CLI（`Agent B`）編修局部單元，皆須透過 `scripts/build_context_envelope.py` 建立確定性脊椎信封（或執行 `scripts/run_scoped_manuscript_pass.py`），嚴禁僅傳遞手寫摘要；寫入仍鎖定目標單元，回傳後須經 `scripts/verify_delegate_numbers.py` 與 `scripts/audit_candidate_text.py` 驗收後方可採納。

受管專案模式或專案術語作業請依 [state-and-authority.md](references/state-and-authority.md) 執行：沿用既有狀態，僅在持續協調確實缺乏紀錄時執行 `scripts/init_manuscript_state.py`（切勿為單次編輯或新回合重建），動筆前先讀已確認術語，新建議應與確認選擇分離，並區分設定掃描與詞彙完整性。

## Langkah kerja

1. **Tetapkan mode lebih dulu** (tabel di atas). Jangan naikkan satu paragraf edit
   menjadi full-paper review; jangan turunkan permintaan "perbaiki seluruh naskah"
   menjadi revisi satu kalimat.
2. **Inventaris konteks**: baca bagian yang diminta + tetangganya, catat istilah yang
   dikunci penulis (`references/state-and-authority.md`), lalu tulis daftar klaim yang
   boleh diubah dan yang tidak.
3. **Tulis ulang sebatas bukti** — jangan tambah angka, sitasi, mekanisme, atau metrik
   yang tidak ada di berkas; klaim yang tidak didukung ditandai, bukan dikarang.
4. **Klasifikasikan perubahan** sebelum menyunting: Class A (klaim/pertanyaan/kontribusi),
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
- **Aksara campur 简/繁** → pakai varian yang diminta konsisten; jangan konversi
  otomatis seluruh berkas.

## Guardrail

- Jangan menambah temuan, sitasi, atau angka yang tidak ada di sumber yang dibaca.
- Jangan menghapus klaim penulis yang terverifikasi hanya karena terdengar lemah.
- Jangan menyebut "siap submit" bila sebagian pemeriksaan di-skip.
- Jangan memakai panduan `zh-tw` untuk naskah berbahasa Inggris; gunakan
  `academic-writing-skills`.

## Kriteria selesai

- Perubahan tercatat per Class dan cocok dengan permintaan (tanpa perluasan diam-diam).
- Skrip pemeriksaan yang relevan dijalankan; exit code dan keluarannya dilaporkan apa adanya.
- Klaim yang belum terverifikasi dan berkas yang belum diperiksa disebut eksplisit.

## Sumber

- https://github.com/WenyuChiou/academic-writing-skills — repo upstream, plugin v2.5.0
- https://github.com/WenyuChiou/academic-writing-skills/blob/main/skills/academic-writing-skills-zh-tw/SKILL.md — sumber teks 任務分流
- https://github.com/WenyuChiou/academic-writing-skills/releases/latest — tag v2.5.0, 2026-12-20
- https://github.com/WenyuChiou/ai-research-skills — katalog induk
