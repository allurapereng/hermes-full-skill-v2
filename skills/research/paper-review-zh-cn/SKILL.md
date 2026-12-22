---
name: paper-review-zh-cn
description: 'Use when menilai naskah akademik Mandarin sederhana (审稿).'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [research, paper-review, peer-review, academic-writing, zh-cn]
triggers: ["帮我审这篇论文", "审稿意见", "同行评审", "修改轮次评估", "回归检查先前意见", "审查备忘录"]
dependencies: [academic-writing-skills-zh-cn]
metadata:
  hermes:
    category: research
---

> 本档为 paper-review 的简体中文指引。同一功能只需选一种语言入口；指引语言不改变作者指定的稿件或交付语言。程式、schema 与英文写作范例保留原文。

<a id="paper-review"></a>
# 论文审查

## When to use

- 使用者要求评论、科学审查、优先修改意见、由上而下的全面审阅、修改轮次评估、针对先前意见的回归检查或审查备忘录（而非一般起草）。
- 需要依研究设计、证据与投稿发表处，选取最小适用的方法／领域／审稿轮次／审稿人模块。
- 有前一轮审查意见、回复信或版本差异，需要跨轮次状态（已解决／部分解决／未解决／倒退）检查。
- 稿件为简体中文，或作者指定以简体中文交付审查意见。

**Bukan untuk:** 一般起草、改写或润稿（用 `academic-writing-skills-zh-cn`）；文件内容撷取、注解、追踪修订与视觉算图（用文件或 PDF 技能）；非学术文本的校对；假冒具名审稿人或代写期刊审稿意见。

## Langkah kerja

1. **建立审查基准。** 确认处理范围（稿件与随附产物）、纯审查或授权修改、稿件原型与研究设计、投稿发表处、前一版草稿与先前意见、候选模块、无法取得的来源。优先采用明确指明的审查轮次；未提供时用 `developmental`／`substantive`／`integration`／`submission`，切勿从文字品质、档名或意见数量推断 R1–R4。细节：`references/bagian-4.md`。
2. **载入契约。** 套用选用模块前读 `references/overlay-contract.md`；仅在跨轮次进度属于范围时读 `references/round-calibration.md`；有评分准则或版本比较时用 `references/review-checklist-and-cases.md`。
3. **渐进式选模块。** 从对话、标题、摘要、方法、图表推断候选模块，选涵盖实际研究的最小集合，并在审查表头宣告。细节：`references/bagian-5.md`。
4. **执行审查。** 套用基础技能四轮检视，再用选定模块深化（不重复）。细节：`references/bagian-7.md`。
5. **产出备忘录。** 表头、跨轮次状态、按优先顺序排列的行动项目、链接章节的意见、写作与陈述标记、下一步指示。细节：`references/bagian-9.md`。
6. **除非使用者明确授权，否则不编辑稿件。** 要求审阅、评论、提供意见或评估某轮次皆属唯读操作。

<a id="use-the-manuscript-integrity-base"></a>
## 使用稿件完整性基础

使用 `academic-writing-skills-zh-cn` 作为生命周期、证据、散文、变更影响与发布检查的稿件完整性基础。将本技能作为审查编排器，仅选取该稿件所需的方法、领域、审查轮次、发表期刊／会议或审稿人模块。

除非使用者授权修改，否则切勿编辑稿件。要求审阅、评论、提供意见或评估某轮次皆属唯读（不变更内容）操作。请使用适当的文件或 PDF 技能进行内容撷取、新增注解、追踪修订与视觉算图呈现。

<a id="establish-the-review-basis"></a>
## 建立审查基准

- `references/bagian-4.md`
<a id="select-modules-progressively"></a>
## 渐进式选取模块

- `references/bagian-5.md`
<a id="support-new-domain-modules"></a>
## 支援新领域模块

将可重复使用的领域知识保留在直接参考文件中，而非扩充此路由文件。贡献的模块应包含：

1. 明确的触发与排除线索
2. 方法与证据检查
3. 主张处理范围与替代解释检查
4. 相关时的图形、表格、方程式与可重现性检查
5. 不含项目事实的术语注意事项
6. 至少一项路由或边界评估

将该模块加入路由清单与架构测试中。将教授、实验室、期刊与项目规则保留在单独的条件叠加层中。

<a id="run-the-review"></a>
## 执行审查

- `references/bagian-7.md`
<a id="protect-evidence-and-reviewer-boundaries"></a>
## 保护证据与审查者边界

切勿捏造机制、引用、事实、门槛值、分析、先前意见或审稿人偏好。要求解释 “why” 并不代表授权撰写缺乏分析或文献支持的因果叙事。

切勿从散文文字推断其为 AI 所撰写。仅报告可观察到的特征，例如模糊的主词、陈腔滥调的过渡词、空洞的强调词、重复的节奏、重复的综合归纳或缺乏支持的机制。

在缺乏先前指示与当前证据的情况下，切勿断言跨轮次问题已获解决。回复信或已解决的意见讨论串仅是作者主张的证据，并非当前产物已包含所要求变更的证据。除非经已确认的投稿处、报告准则、作者或审稿人要求明确规定，否则切勿将个人偏好列为阻碍项目。

<a id="output-format"></a>
## 产出格式

- `references/bagian-9.md`
<a id="safety-and-restraint"></a>
## 安全与克制

保持直接、技术精确且尊重。切勿假冒特定具名审稿人、表达沮丧或使用羞辱性言词。绝不可因稿件处于后期轮次而隐瞒效度、伦理、证据或元数据问题。

## Contoh

```text
REVIEW PROFILE: general scientific
PAPER: <title>
MODE: review only
STAGE OR ROUND: substantive
MODULES: quantitative-psychometrics-sem.md — 量表信度与 SEM 适配
SOURCE BASIS: manuscript v3 + 作者回复信；无原始数据
READINESS: 投稿前需先解决识别性与缺失值处理

1. [Methods, p.7] 缺失值以整列删除，未报告比例（效度／证据，S2，未解决）
   -> 报告缺失比例，或改以多重插补并附敏感度分析。
```

## Edge case

- **没有明确轮次** → 用成熟度标签，不猜 R1–R4。
- **只有摘要或部分章节** → 降级为范围受限的审查，列出无法核实的项目。
- **作者提供回复信** → 仍是作者主张；需比对当前稿件内容才可标记已解决。
- **稿件为混合型研究** → 可载入多个模块，但每个模块都要有明确触发理由。
- **非实证作品** → 不要套用样本数或实验检查清单。
- **参考档案缺失** → 说明缺口并停止使用该模块，不要凭空重建。

## Guardrail

- 切勿编辑稿件，除非使用者明确授权修改。
- 切勿捏造引用、机制、门槛值、分析或审稿人偏好。
- 切勿从文风推断 AI 作者身分；只报告可观察特征。
- 个人偏好不得列为阻碍项目，除非有已确认的规范依据。
- 不要以固定意见数量为目标，也不要对不存在的章节捏造意见。

## Kriteria selesai

- 备忘录含表头、跨轮次状态（若有先前证据）、按优先顺序排列且附位置与严重度的行动项目。
- 每个重大问题都有证据状态、受影响产物与是否阻碍下一阶段的判定。
- 引用的模块与其触发理由在表头可追溯。

## Sumber

- https://github.com/WenyuChiou/academic-writing-skills/blob/main/skills/paper-review-zh-cn/SKILL.md
  — 来源标准；bagian-4/5/7/9 依上游这份文件拆分。
- https://github.com/WenyuChiou/academic-writing-skills/blob/main/skills/paper-review/SKILL.md
  — 英文标准版本（模块契约与输出格式）。
- https://github.com/WenyuChiou/academic-writing-skills/blob/main/README.md
