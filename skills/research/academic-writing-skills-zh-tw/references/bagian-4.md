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

<a id="confirm-venue-direction-format-and-style"></a>
