---
name: crossframe-essay
description: "Use when drafting CrossFrame critical insight essays."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- crossframe
- essay
- chinese
- longform
triggers:
- 需要 CrossFrame 结构洞察长文或公共评论
- crossframe-suite 已把任务路由到文章输出
- 需要结构洞察底稿、文章类型选择与正文
dependencies:
- ../crossframe/SKILL.md
- references/evidence-and-search-rules.md
- protocols/essay-protocol.md
metadata:
  hermes:
    category: software-development
---

# Crossframe essay

## When to use

- Use for Chinese critical insight essays, public commentary, concept essays, long-form reader replies, and structure-to-article drafting.
- 用户显式调用 CrossFrame Essay，或 `crossframe-suite` 已把 CrossFrame 任务路由到文章输出时。
- 需要先出 `结构洞察底稿`，再按文章类型选技法、转译成 `文章正文` 的长文任务。

- Bukan untuk: 通用写作/润色/翻译（没有显式 CrossFrame 上下文时不要用）、短答、备忘录、表格、纯诊断或学术摘要，以及新闻事实核查；这些场景不用本 skill 的文章协议与九项类型选择器。

## Alur kerja

1. 判断写作模式（自动成文 / 互动打磨），读取 `../crossframe/SKILL.md`。
2. 读取 `../crossframe/references/runtime-read-policy.md` 和 `../crossframe/references/read-routing-map.md`，把主题路由到相应 CrossFrame protocol。
3. 复用 `../crossframe/templates/read-state-capsule.md` 规定的 `v5-read-state-capsule`；若上游未生成，回到 `../crossframe/SKILL.md` 补齐，不在 essay 内重新发明源路由。
4. 用 `../crossframe/worksheets/source-anchor-integrity-check.md` 检查文章中心命题、机制候选、高风险概念、行动边界和文章转译是否能回指胶囊源锚点；不能回指的内容必须标为“本文推断 / 表达转译 / 外部思想映射”。
5. 读取 `references/evidence-and-search-rules.md` 和 `../crossframe/references/source-ledger-workflow.md`，决定本次是否需要联网或查源，并统一写入来源台账。
6. 按需读取 `references/critical-insight-principles.md`。
7. 自动成文时读取 `protocols/essay-protocol.md`，互动打磨时读取 `protocols/interactive-drafting-protocol.md`。
8. 先生成 `结构洞察底稿`，底稿中写出 `文章类型推荐与待选择`，但不先读取写作技法文件。
9. 底稿后确认文章类型：已有 article_type 则采用；自动成文未指定时记录合理推荐并继续；只有用户要求互动选择时才完整展示九项选择器并等待。
10. 文章类型确认后，再读取技法路由表和技法文件，然后生成 `文章正文`：读取 `references/article-technique-routing-map.md`，默认最多读取 3 个核心技法 + 2 个辅助技法，再读取对应 `references/writing-techniques/*.md` 文件。
11. 补全底稿中的 `文章类型与写作技法选择` 字段，再从底稿转译出 `文章正文`。
12. 自查：底稿→正文的每个中心命题、机制与高风险概念都能回指源锚点；不能回指的已明确标注。

## Aturan kerja

- Use only after explicit CrossFrame Essay invocation or after `crossframe-suite` routes a CrossFrame task into article output.
- Do not use as a generic writing skill outside explicit CrossFrame context.
- The skill body is intentionally Chinese-canonical; English metadata is for discovery and does not replace the original Chinese terms.
- Use only after explicit CrossFrame invocation or `crossframe-suite` routing; do not apply it as a generic default reasoning layer.
- It structures analysis, drafting, and review, but does not replace source verification, domain expertise, or legal, medical, or financial judgment.
- 自动成文：一次性输出 `结构洞察底稿` 和 `文章正文`，默认 `output_mode=full-visible-v5-longform`。
- 互动打磨：给候选开头、中心命题和文章骨架，再逐段推进。
- 默认遵守 `../crossframe/references/runtime-read-policy.md`：正常成文不读取 evals、examples、完整成功/失败案例、全量 v5 大索引或全量 50 技法卡。
- 自动成文：读取 `templates/insight-dossier-template.md` 和 `templates/essay-output-template.md`；默认执行 `full-visible-v5-longform`。
- 互动打磨：读取 `templates/interactive-session-template.md`。
- 如果主题涉及公共议题、最新事实、真实组织、平台、政策、公司、人物、法律、技术标准或数据，必须查源并按 `../crossframe/references/source-ledger-workflow.md` 写来源台账；来源只进入证据边界、反例、现实案例和事实限制，不接管文章命题。
- 如果主题是私人关系、泛论随笔、哲学概念或用户给出的虚构/概括性材料，默认不联网，除非用户要求或文章需要现实来源来避免误导。
- 如果启用概念上升，先从 CrossFrame 机制抽象上位概念，再选择中西经典、历史经验、理论或文学互文，最后回落到现实判断。
- 自动成文先写 `正文声口方案`，再成文。声口由 suite 传入的 `voice_mode` 决定：`neutral-analysis` / `neutral-decisive` / `editorial-reply` / `editorial-commentary`。只有显式短答/中性报告/备忘录/表格/纯诊断/学术摘要才关闭声口或长文档位。
- 先生成 `结构洞察底稿`，再展示文章类型选择器；文章类型选择器只在底稿之后、正文之前出现。文章类型只决定正文组织和写作技法读取，不改变事实边界、判断档位、连续联读包、证据责任和质量闸。
- 写作技法只在文章类型确认后按需读取。每次默认最多读取 3 个核心技法 + 2 个辅助技法；不得全量读取 50 个技法文件。技法只能改变表达结构，不能越过 `v5-read-state-capsule` 的源锚点边界新增事实、强判断或框架原义。

## Perintah kunci

```bash
# 1) 确认上游胶囊与协议文件存在
ls -la ../crossframe/templates/read-state-capsule.md \
       ../crossframe/references/runtime-read-policy.md \
       ../crossframe/references/read-routing-map.md
rg -n "v5-read-state-capsule|article_type|源锚点" ../crossframe/templates/read-state-capsule.md

# 2) 列出本次允许按需读取的技法（不要一次全读）
wc -l references/article-technique-routing-map.md
ls references/writing-techniques/ | head

# 3) 产出物骨架（两个一级区块）
# # 结构洞察底稿
# # 文章正文
```

## Jebakan

- **GEJALA**: 直接把 50 个技法文件全读一遍，上下文爆炸且技法越权新增判断。**OBAT**: 先定文章类型，再读最多 3 核心 + 2 辅助。
- **GEJALA**: 没有 `v5-read-state-capsule` 就在 essay 里自造源路由。**OBAT**: 回 `../crossframe/SKILL.md` 补齐胶囊。
- **GEJALA**: 把来源里的观点写进中心命题。**OBAT**: 来源只进证据边界/反例/事实限制/案例；命题必须来自底稿源锚点。
- **GEJALA**: 对公共议题不查源。**OBAT**: 涉真实组织/人物/政策/数据时必写来源台账。
- **GEJALA**: 先展示九项选择器再写底稿。**OBAT**: 选择器只在底稿之后、正文之前出现。
- **GEJALA**: 声口模式被静默改掉。**OBAT**: 按 suite 传入的 `voice_mode` 写 `正文声口方案`。

## Guardrail

- 不要在显式 CrossFrame 上下文之外把本 skill 当通用写作层。
- 不要全量读取技法卡或 evals/examples；遵守 runtime-read-policy。
- 不要越过 `v5-read-state-capsule` 的源锚点新增事实、强判断或框架原义。
- 不要跳过来源台账处理公共议题；不要把文章类型选择当作改变事实边界的许可。

## Kriteria selesai

- [ ] `结构洞察底稿` 先行完成，含文章类型推荐与待选择字段。
- [ ] 文章类型确认后才读取技法，且 ≤3 核心 + 2 辅助。
- [ ] 每个中心命题/机制/高风险概念可回指源锚点；不可回指者已标注“本文推断 / 表达转译 / 外部思想映射”。
- [ ] 公共议题附来源台账；声口方案与 `voice_mode` 一致。
- [ ] 输出为 `结构洞察底稿` + `文章正文` 两个完整区块（或互动打磨的对应模板）。

## Rujukan

- references/article-technique-routing-map.md
- references/asli.md
- references/concept-reference-map.md
- references/critical-insight-principles.md
- references/editorial-voice-principles.md
- references/evidence-and-search-rules.md
- references/reference-and-allusion-rules.md
- references/writing-techniques
- protocols/essay-protocol.md
- protocols/interactive-drafting-protocol.md
- templates/insight-dossier-template.md
- templates/essay-output-template.md

## Sumber

- https://ctext.org/
- https://plato.stanford.edu/
- https://owl.purdue.edu/owl/general_writing/academic_writing/essay_writing/index.html
