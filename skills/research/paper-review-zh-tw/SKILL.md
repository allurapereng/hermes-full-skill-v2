---
name: paper-review-zh-tw
description: 'Use when menilai 學術論文 (審稿, 修訂 saran).'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, paper-review, peer-review, academic-writing, zh-tw]
triggers: ["幫我審這篇論文", "審稿意見", "同儕審查", "修改輪次評估", "回歸檢查先前意見", "審查備忘錄"]
dependencies: [academic-writing-skills-zh-tw]
metadata:
  hermes:
    category: research
---

> 本檔為 paper-review 的繁體中文指引。同一功能只需選一種語言入口；指引語言不改變作者指定的稿件或交付語言。程式、schema 與英文寫作範例保留原文。

<a id="paper-review"></a>
# 論文審查

## When to use

- 使用者要求評論、科學審查、優先修改意見、由上而下的全面審閱、修改輪次評估、針對先前意見的回歸檢查或審查備忘錄（而非一般起草）。
- 需要依研究設計、證據與投稿發表處，選取最小適用的方法／領域／審稿輪次／審稿人模組。
- 有前一輪審查意見、回覆信或版本差異，需要跨輪次狀態（已解決／部分解決／未解決／倒退）檢查。
- 稿件為繁體中文，或作者指定以繁體中文交付審查意見。

**Bukan untuk:** 一般起草、改寫或潤稿（用 `academic-writing-skills-zh-tw`）；文件內容擷取、註解、追蹤修訂與視覺算圖（用文件或 PDF 技能）；非學術文本的校對；假冒具名審稿人或代寫期刊審稿意見。

## Langkah kerja

1. **建立審查基準。** 確認處理範圍（稿件與隨附產物）、純審查或授權修改、稿件原型與研究設計、投稿發表處、前一版草稿與先前意見、候選模組、無法取得的來源。優先採用明確指明的審查輪次；未提供時用 `developmental`／`substantive`／`integration`／`submission`，切勿從文字品質、檔名或意見數量推斷 R1–R4。細節：`references/bagian-4.md`。
2. **載入契約。** 套用選用模組前讀 `references/overlay-contract.md`；僅在跨輪次進度屬於範圍時讀 `references/round-calibration.md`；有評分規準或版本比較時用 `references/review-checklist-and-cases.md`。
3. **漸進式選模組。** 從對話、標題、摘要、方法、圖表推斷候選模組，選涵蓋實際研究的最小集合，並在審查表頭宣告。細節：`references/bagian-5.md`。
4. **執行審查。** 套用基礎技能四輪檢視，再用選定模組深化（不重複）。細節：`references/bagian-7.md`。
5. **產出備忘錄。** 表頭、跨輪次狀態、按優先順序排列的行動項目、連結章節的意見、寫作與陳述標記、下一步指示。細節：`references/bagian-9.md`。
6. **除非使用者明確授權，否則不編輯稿件。** 要求審閱、評論、提供意見或評估某輪次皆屬唯讀操作。

<a id="use-the-manuscript-integrity-base"></a>
## 使用稿件完整性基礎

使用 `academic-writing-skills-zh-tw` 作為生命週期、證據、散文、變更影響與發布檢查的稿件完整性基礎。將本技能作為審查編排器，僅選取該稿件所需的方法、領域、審查輪次、發表期刊／會議或審稿人模組。

除非使用者授權修改，否則切勿編輯稿件。要求審閱、評論、提供意見或評估某輪次皆屬唯讀（不變更內容）操作。請使用適當的文件或 PDF 技能進行內容擷取、新增註解、追蹤修訂與視覺算圖呈現。

<a id="establish-the-review-basis"></a>
## 建立審查基準

- `references/bagian-4.md`
<a id="select-modules-progressively"></a>
## 漸進式選取模組

- `references/bagian-5.md`
<a id="support-new-domain-modules"></a>
## 支援新領域模組

將可重複使用的領域知識保留在直接參考檔案中，而非擴充此路由檔案。貢獻的模組應包含：

1. 明確的觸發與排除線索
2. 方法與證據檢查
3. 主張處理範圍與替代解釋檢查
4. 相關時的圖形、表格、方程式與可重現性檢查
5. 不含專案事實的術語注意事項
6. 至少一項路由或邊界評估

將該模組加入路由清單與架構測試中。將教授、實驗室、期刊與專案規則保留在單獨的條件疊加層中。

<a id="run-the-review"></a>
## 執行審查

- `references/bagian-7.md`
<a id="protect-evidence-and-reviewer-boundaries"></a>
## 保護證據與審查者邊界

切勿捏造機制、引用、事實、門檻值、分析、先前意見或審稿人偏好。要求解釋 “why” 並不代表授權撰寫缺乏分析或文獻支持的因果敘事。

切勿從散文文字推斷其為 AI 所撰寫。僅報告可觀察到的特徵，例如模糊的主詞、陳腔濫調的過渡詞、空洞的強調詞、重複的節奏、重複的綜合歸納或缺乏支持的機制。

在缺乏先前指示與當前證據的情況下，切勿斷言跨輪次問題已獲解決。回覆信或已解決的意見討論串僅是作者主張的證據，並非當前產物已包含所要求變更的證據。除非經已確認的投稿處、報告準則、作者或審稿人要求明確規定，否則切勿將個人偏好列為阻礙項目。

<a id="output-format"></a>
## 產出格式

- `references/bagian-9.md`
<a id="safety-and-restraint"></a>
## 安全與克制

保持直接、技術精確且尊重。切勿假冒特定具名審稿人、表達沮喪或使用羞辱性言詞。絕不可因稿件處於後期輪次而隱瞞效度、倫理、證據或中繼資料問題。

## Contoh

```text
REVIEW PROFILE: general scientific
PAPER: <title>
MODE: review only
STAGE OR ROUND: substantive
MODULES: quantitative-psychometrics-sem.md — 量表信度與 SEM 適配
SOURCE BASIS: manuscript v3 + 作者回覆信；無原始資料
READINESS: 投稿前需先解決識別性與缺失值處理

1. [Methods, p.7] 缺失值以整列刪除，未報告比例（效度／證據，S2，未解決）
   -> 報告缺失比例，或改以多重插補並附敏感度分析。
```

## Edge case

- **沒有明確輪次** → 用成熟度標籤，不猜 R1–R4。
- **只有摘要或部分章節** → 降級為範圍受限的審查，列出無法核實的項目。
- **作者提供回覆信** → 仍是作者主張；需比對當前稿件內容才可標記已解決。
- **稿件為混合型研究** → 可載入多個模組，但每個模組都要有明確觸發理由。
- **非實證作品** → 不要套用樣本數或實驗檢查清單。
- **參考檔案缺失** → 說明缺口並停止使用該模組，不要憑空重建。

## Guardrail

- 切勿編輯稿件，除非使用者明確授權修改。
- 切勿捏造引用、機制、門檻值、分析或審稿人偏好。
- 切勿從文風推斷 AI 作者身分；只報告可觀察特徵。
- 個人偏好不得列為阻礙項目，除非有已確認的規範依據。
- 不要以固定意見數量為目標，也不要對不存在的章節捏造意見。

## Kriteria selesai

- 備忘錄含表頭、跨輪次狀態（若有先前證據）、按優先順序排列且附位置與嚴重度的行動項目。
- 每個重大問題都有證據狀態、受影響產物與是否阻礙下一階段的判定。
- 引用的模組與其觸發理由在表頭可追溯。

## Sumber

- https://github.com/WenyuChiou/academic-writing-skills/blob/main/skills/paper-review-zh-tw/SKILL.md
  — sumber kanonik; bagian-4/5/7/9 mengikuti bagian upstream ini.
- https://github.com/WenyuChiou/academic-writing-skills/blob/main/skills/paper-review/SKILL.md
  — versi Inggris kanonik（模組契約與輸出格式）.
- https://github.com/WenyuChiou/academic-writing-skills/blob/main/README.zh-TW.md
