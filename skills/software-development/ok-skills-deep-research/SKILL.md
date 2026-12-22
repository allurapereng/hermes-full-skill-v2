---
name: ok-skills-deep-research
description: "Use when a cited multi-chapter research report is needed."
vendor: ok-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# deep-research

生成对标券商/第三方研究机构标准的深度调研报告。主 agent 调度 4 个子 agent Task
（大纲 / 数据 / 预检 / 装配）加 1 轮主控并行派发章节，中间数据走临时文件，最终报告落在
skill 目录的 `reports/`。

- **架构**：主 agent 调度 4 个子 agent Task（大纲/数据/预检/装配）+ 1 轮主控并行派发章节，
  中间数据走临时文件
- **数据源**：在线模式 → 工具内置引擎（Layer 0，如有）+ 大纲建议源定向搜索（Layer 1）+
  `sources.json` 优质源搜索（Layer 2）并行 → 按质量触发免费源补强（Layer 3 兜底）→
  Scrapling 批量抓取；离线模式 → 用户指定的本地文件（md/txt/pdf/docx）
- **输出**：`$TMPDIR/outline.json`（临时，非最终报告）
- **最终报告**：保存到 skill 目录下的 `reports/`
- **参考文件**：`RULES.md`（硬约束/反模式）、`TYPES.md`（分类标准/编号规范）、
  `profiles.json`（三档模式参数，修改后重启软件即全局生效）
- **容错原则**：调研不阻塞。所有脚本/命令调用必须有兜底路径；主路径失败 → 自动尝试替代
  方案（换 `sys.executable` / 检查路径 / 直接 Python 实现）→ 三次失败后向用户报告具体问题。

## When to Use

- 用户要一份有章节、有引用、有数据池的深度调研报告（行业 / 公司 / 技术专题），
  而不是一段摘要或几条搜索结果。
- 需要 quick / standard / deep 三档之一，并且要求字数、章节数、来源密度可核查。
- 需要把一个主题拆成子问题，多 agent 并行写章节，再统一引用和 QA。
- Bukan untuk: 单页摘要、新闻快讯、学术论文投稿写作（pakai `research-paper-writing` /
  `academic-writing-skills`）、只需要网页抓取（pakai `scrapling` 或 `web_extract`）、
  或没有来源要求的头脑风暴。

## Alur kerja

1. **Task 1 — 主题分析与大纲**：读取 `prompts/task1_outline.md`，替换 `{TMPDIR}`、
   `{TOOLSDIR}`、`{LANG}`、`{CURRENT_YEAR}` 后执行；产出 `{TMPDIR}/outline.json`
   （quick 5-8 章 / standard 8-10 章 / deep 10-12 章，以 `profiles.json` 为准）。
   每章必须有 `sections[]`，并至少包含 1 个反方观点子问题。
2. **Task 2 — 数据收集 + 结构化数据池**：在线走 Layer 0-3 + Scrapling；离线读本地文件。
   产出 `data-pool.json`，事实放 `facts[]`，冲突放 `controversies[]`；连续 3 个不同域名
   404 时 2 分钟上限后停止，不得编造来源。
3. **Task 3 — 章节撰写**：主控并行派发章节 agent（`prompts/task3_chapter_agent.md`），每章按
   `outline.json` 的 `sections[]` 写，引用写成 `[N]` 并在末尾附 `(来源，年份)`。
4. **Task 4 — 验证 + 装配 + QA**：主 agent 用 `tools/dr_tools.py` 顺序执行下列命令；
   装配后跑 `qa-report`，把评分和问题清单回填到报告元数据。
5. **Kontrol kualitas**: 任一章 `validate-chapter` 不过，回到 Task 3 重写该章，不要只改
   总报告；`year-density` 检查近三年来源占比，`check-datapool` 检查事实字段完整性。
6. **清理**：装配成功后删除 `{TMPDIR}`（Linux/macOS `rm -rf "$TMPDIR"`；原流程中的
   PowerShell `Remove-Item -Recurse -Force` 等价）。

## Perintah nyata

```bash
# 让脚本自己报用法与参数（比猜参数可靠）
python3 tools/dr_tools.py --help
python3 tools/dr_tools.py qa-report --help
python3 tools/dr_tools.py validate-all-chapters --help

# 单章与批量结构检查
python3 tools/dr_tools.py check-encoding reports/outline.json
python3 tools/dr_tools.py validate-chapter --expected-sections 3 reports/ch01.md
python3 tools/dr_tools.py validate-all-chapters --chapters-dir "$TMPDIR/chapters" --chapters 8

# 数据池、年份密度、装配
python3 tools/dr_tools.py check-datapool "$TMPDIR/data-pool.json"
python3 tools/dr_tools.py year-density --target-year 2026 reports/ch01.md
python3 tools/dr_tools.py assemble-report \
  --outline "$TMPDIR/outline.json" --chapters-dir "$TMPDIR/chapters" \
  --datapool "$TMPDIR/data-pool.json" --mode standard --target-year 2026 \
  --output reports/2026-topic.md

# 可信评估、引用转换、货币转义、最终 QA
python3 tools/dr_tools.py generate-confidence-section "$TMPDIR/data-pool.json"
python3 tools/dr_tools.py convert-citations --datapool "$TMPDIR/data-pool.json" reports/2026-topic.md
python3 tools/dr_tools.py escape-currency reports/2026-topic.md
python3 tools/dr_tools.py qa-report --mode standard --target-year 2026 reports/2026-topic.md
```

```json
{
  "mode": "standard",
  "target_year": 2026,
  "facts": [
    {"claim": "…", "value": "…", "source": "https://…", "year": 2025}
  ],
  "controversies": [
    {"question": "…", "positions": [{"source": "…", "view": "…"}]}
  ]
}
```

## Jebakan

- **不要跳过 Task 2 的数据池**：直接写章节会让 `convert-citations` 和 `generate-confidence-section`
  找不到 `data-pool.json`，QA 分数直接掉档。
- **`--mode` 与章节数必须一致**：quick/standard/deep 的 `min_chapters`/`max_chapters` 来自
  `profiles.json`；用 quick 参数配 10 章会被 `qa-report` 判不通过。
- **`$TMPDIR` 不是固定路径**：Windows/Linux 不同；脚本调用前先 `echo "$TMPDIR"` 确认，
  并把路径写进 outline，否则章节 agent 写到别处。
- **年份密度**：`year-density` 过低说明来源陈旧；不要用旧数据冒充“最新”，补搜索或明确
  标注数据截止年。
- **引用格式**：正文用 `[N]`，装配后再 `convert-citations`；先转换后写章节会破坏编号映射。
- **中文全角符号/编码**：`check-encoding` 会抓 BOM/Mojibake；从 PDF 复制来的文本常见
  全角破折号和不可见字符，先清洗再装配。
- **Scrapling 未注册**：Task 2 显示 `🌐 webfetch 抓取` 说明退回 webfetch，速度慢但仍可完成；
  安装后必须重启工具，MCP Server 才加载（见 `references/8.md`）。
- **搜索脚本可以失败**：连续 3 个不同域名 404 后停止，不要继续耗尽时间；把缺口写进
  “数据缺口”而不是编造数字。
- **临时文件不要提交**：`outline.json`、章节草稿、`data-pool.json` 只在 `$TMPDIR`；最终只交付
  `reports/*.md`。

## Verifikasi

- `python3 tools/dr_tools.py qa-report --mode <mode> --target-year <year> <file>` 输出分数与
  问题列表；分数低于 `RULES.md` 阈值时不得声称完成。
- `validate-all-chapters` 对所有章节返回通过；故意删一个 `##` 标题后必须报错（uji negatif）。
- `check-datapool` 通过，且每个 `facts[]` 都有可解析 URL 与年份。
- 报告内每个 `[N]` 都能在参考文献列表找到对应条目（`extract-sources` 数量一致）。
- 运行命令两次，输出一致；装配前后文件字节数变化可解释。

## Rujukan

- `references/0-task.md` — 支付级质量标准（缺任何一项即降级）
- `references/1-agent.md` — 主 agent 调度流程
- `references/3-task-2.md` — 数据收集
- `references/3-task-3-agent.md` — 章节 agent 指令模板
- `references/6.md` — 输出文件管理
- `references/7.md` — 工具依赖速查
- `references/8.md` — 安装与配置（Scrapling MCP）
- `references/9-windows-macos-linux.md` — 跨平台编码规范

## Sumber

- https://github.com/hoolulu/deep-research — repositori asal skill deep-research.
- https://github.com/mxyhi/ok-skills — sumber paket ok-skills (RULES.md, TYPES.md, prompt).
- https://github.com/D4Vinci/Scrapling — Scrapling, mesin抓取 default beserta mode stealth.
- https://github.com/mxyhi/ok-skills/blob/main/deep-research/TYPES.md — 分类标准与章节结构表.
