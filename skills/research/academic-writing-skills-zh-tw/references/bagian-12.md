# 將確定性審查作為證據而非評判

## 將確定性審查作為證據而非評判

受管流程在適用時執行隨附指令碼（所有相符項皆須在脈絡中判讀；指令碼通過絕不取代實質閱讀）：

- `scripts/manuscript_check.py`：統一單一入口體檢工具，依副檔名與 `--stage` 自動串跑散文、`.docx` OOXML、表格／圖說、LaTeX／BibTeX、狀態一致性與三件套檢核
- `scripts/audit_manuscript_state.py`：驗證狀態完整性、來源連結、問題對齊、維度覆蓋率與發布阻礙
- `scripts/audit_text_consistency.py`：擷取支援格式文本並掃描已鎖定字串、禁用異體詞與事實衝突
- `scripts/audit_prose_patterns.py`：檢報完全重複、句首／片語重複、陳腔濫調、非技術字詞過度使用與圖表關聯行內數值過載（`PROSE018`），不聲稱 AI 撰寫
- `scripts/audit_candidate_text.py`：依專案術語、禁用異體詞與散文設定檔掃描提議段落並記錄雜湊值
- `scripts/build_context_envelope.py`：抽取確定性架構脊椎與受限脈絡信封（含唯讀 `.paper/`、狀態與下游依賴鎖）
- `scripts/verify_delegate_numbers.py`：驗證 `strict_preservation` 或 `curated_salience` 數值溯源、正負號、省略對帳與 `Class B` 下游孤兒警示
- `scripts/run_scoped_manuscript_pass.py`：執行／驗證跨代理編修（`agy`、`codex`、`claude`、`command`、`envelope-only`）並提供雙通道 JSON 隔離
- `scripts/apply_verified_pass.py`：失敗關閉回寫器，將通過 `PASS*` 驗證的編修寫入 `.docx`（預設追蹤修訂）、`.tex` 或 `.md`
- `scripts/init_writing_ledger.py` 與 `scripts/audit_handoff.py`：選用之 `.writing/<stem>.ledger.json`／`<stem>.outline.md` 與範圍雜湊記錄（`COVERAGE_COMPLETE` ≠ 編輯認證）
- `scripts/audit_revision_triad.py`：核對 Clean Revision、Track-Change Final 與 Response Document 一致性（`working-draft` 或 `final`）
- `scripts/audit_docx_structure.py`：依精確 OOXML 標籤檢查修訂追蹤、修訂者、批註、父項回覆連結、功能變數與預留位置
- `scripts/audit_citations.py`：針對 `.docx` 與 `.md` 稿件執行正文引文與參考文獻雙向對帳（支援作者年份制與編號制）
- `scripts/audit_companion_limits.py`：檢查 Highlights（`<= 85` 字元）、Abstract 字數、圖說同步、`-$40K` 符號、CSV `available`/`NA`、子量表步長與 `COMP007`–`COMP010`
- `scripts/audit_figure_style.py`：檢查 Matplotlib 繪圖碼與 PNG 寬度，偵測圖內標題／圖例、字形陷阱、刻度碰撞、軸尺度漂移、圖內 `Note:` 與 `Panel A/B` 標籤（`FIG007`）、`< 11 pt` 微小文字（`FIG008`）與 `.bar_label()` 柱頂雜訊（`FIG009`）
- `scripts/run_regression_tests.py`：以隨附失敗案例驗證各審查指令碼

<a id="gate-the-exact-candidate-and-run-four-passes"></a>
