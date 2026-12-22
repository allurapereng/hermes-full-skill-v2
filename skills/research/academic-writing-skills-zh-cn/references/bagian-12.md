# 将确定性审查作为证据而非评判

## 将确定性审查作为证据而非评判

受管流程在适用时运行随附指令码（所有相符项皆须在脉络中判读；指令码通过绝不取代实质阅读）：

- `scripts/manuscript_check.py`：统一单一入口体检工具，按扩展名与 `--stage` 自动串跑散文、`.docx` OOXML、表格／图注、LaTeX／BibTeX、状态一致性与三件套核查
- `scripts/audit_manuscript_state.py`：验证状态完整性、来源连结、问题对齐、维度覆盖率与发布阻碍
- `scripts/audit_text_consistency.py`：撷取支援格式文本并扫描已锁定字串、禁用异体词与事实冲突
- `scripts/audit_prose_patterns.py`：检报完全重复、句首／片语重复、陈腔滥调、非技术字词过度使用与图表关联行内数值过载（`PROSE018`），不声称 AI 撰写
- `scripts/audit_candidate_text.py`：依项目术语、禁用异体词与散文设定档扫描提议段落并记录杂凑值
- `scripts/build_context_envelope.py`：抽取确定性架构脊椎与受限脉络信封（含只读 `.paper/`、状态与下游依赖锁）
- `scripts/verify_delegate_numbers.py`：验证 `strict_preservation` 或 `curated_salience` 数值溯源、正负号、省略对账与 `Class B` 下游孤儿警示
- `scripts/run_scoped_manuscript_pass.py`：执行／验证跨代理编修（`agy`、`codex`、`claude`、`command`、`envelope-only`）并提供双通道 JSON 隔离
- `scripts/apply_verified_pass.py`：失败关闭回写器，将通过 `PASS*` 验证的编修写入 `.docx`（默认修订追踪）、`.tex` 或 `.md`
- `scripts/init_writing_ledger.py` 与 `scripts/audit_handoff.py`：选用之 `.writing/<stem>.ledger.json`／`<stem>.outline.md` 与范围杂凑记录（`COVERAGE_COMPLETE` ≠ 编辑认证）
- `scripts/audit_revision_triad.py`：核对 Clean Revision、Track-Change Final 与 Response Document 一致性（`working-draft` 或 `final`）
- `scripts/audit_docx_structure.py`：依精确 OOXML 标签检查修订追踪、修订者、批注、父项回复连结、功能变数与预留位置
- `scripts/audit_citations.py`：针对 `.docx` 与 `.md` 稿件执行正文引文与参考文献双向对账（支持作者年份制与编号制）
- `scripts/audit_companion_limits.py`：检查 Highlights（`<= 85` 字符）、Abstract 字数、图注同步、`-$40K` 符号、CSV `available`/`NA`、子量表步长与 `COMP007`–`COMP010`
- `scripts/audit_figure_style.py`：检查 Matplotlib 绘图码与 PNG 宽度，侦测图内标题／图例、字形陷阱、刻度碰撞、轴尺度漂移、图内 `Note:` 与 `Panel A/B` 标签（`FIG007`）、`< 11 pt` 微小文字（`FIG008`）与 `.bar_label()` 柱顶杂讯（`FIG009`）
- `scripts/run_regression_tests.py`：以随附失败案例验证各审查指令码

<a id="gate-the-exact-candidate-and-run-four-passes"></a>
