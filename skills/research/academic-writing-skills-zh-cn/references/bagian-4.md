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

<a id="confirm-venue-direction-format-and-style"></a>
