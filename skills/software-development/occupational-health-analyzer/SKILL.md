---
name: occupational-health-analyzer
description: Use when analisa data kesehatan kerja dan risiko jabatan.
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [occupational-health, ergonomics, sedentary, vdt, shift-work, k3]
triggers:
  - "请求职业健康评估、工作环境改进建议或职业病风险预警"
  - "任务涉及久坐、视屏终端、倒班、重复性劳损或工作压力"
  - "user meminta /work trend, /work status, /work recommend, /work assess"
dependencies: [python3]
metadata:
  hermes:
    category: software-development
    tags: [health, ergonomics, occupational]
    related_skills: [travel-health-analyzer, family-health-analyzer]
---

# Occupational health analyzer

Analisa data kesehatan kerja: risiko 久坐 (sedentary), 视屏终端 (VDT), 倒班 (shift),
重复性劳损 (RSI), 工作压力, plus penilaian 人机工程 (workstation/chair/monitor/keyboard).

## When to use

- 用户使用 `/work trend`、`/work status`、`/work recommend`、`/work assess`。
- 需要评估工作相关健康风险、人机工程问题或职业健康趋势。
- 任务涉及久坐、视屏终端、倒班、重复性劳损或工作压力等职业风险分析。
- 用户请求职业健康评估、工作环境改进建议或职业病风险预警。
- 已有 `/work issue`（记录症状）或 `/work ergonomic`（评估工作站）的结果，需要分析。

Bukan untuk: diagnosis penyakit akibat kerja atau surat keterangan (itu ranah dokter/okupasi); klaim asuransi/keputusan kepegawaian;数据来源为急性病或急救场景（急性危机 → 医疗服务）; kesehatan umum non-kerja → `travel-health-analyzer` / `family-health-analyzer`.

## Alur

1. **读取档案** `data-example/occupational-health-tracker.json`；检查文件存在、结构完整、数据点足够（至少 3 次记录才有趋势可言）。
2. **评分 per domain** (0-10 tiap dimensi):
   - **久坐风险**: 久坐时间 (>8h=10, 6-8h=7, 4-6h=4, <4h=1) + 休息频率 (无=10, 每3h+=8, 每2h=5, 每小时=2) + 每周运动 (0min=10, <60=7, 60-150=4, >150=1) + 现有症状 (严重=10, 中度=7, 轻度=4, 无=1)。总分 4-40：低 4-13 / 中 14-26 / 高 27-40。
   - **视屏终端 (VDT)**: 屏幕时间 + 20-20-20 法则遵守 + 照明 (差=10, 较差=7, 一般=4, 良好=1) + 视疲劳症状。
   - **倒班**: 夜班频率、轮转速度、恢复时间（未定义项记 `unknown`，不要编分）。
   - **劳损 (RSI)**: 重复动作、腕部/颈肩痛、工时。
   - **压力**: 工作负荷、控制感、支持。
3. **综合风险** = `max(久坐, 视屏, 倒班, 劳损, 压力)`；`≥27` 的高风险因素 ≥2 个 → 综合等级上调一级；`14-26` 的中风险因素 ≥3 个 → 上调一级。
4. **人机工程评分** (0-5 per item): 可调节性、腰椎支撑、座椅深度、扶手、显示器高度、键盘位置、环境（照明/噪声/温度）。
5. **趋势与关联**：与睡眠、运动、心理健康、慢性病模块做关联（相关不等于因果）。
6. **输出**：风险表 + 优先改进项（姿势、休息提醒、设备、环境）+ 预警 + 建议清单。

## Perintah kunci

```
总分 = 久坐时间 + 休息频率 + 运动时间 + 现有症状
范围：4-40分
低风险 4-13 / 中风险 14-26 / 高风险 27-40
```

```
综合风险分数 = max(久坐风险, 视屏风险, 倒班风险, 劳损风险, 压力风险)

如果有多个高风险因素（≥27分），综合风险等级上调一级
如果有3个及以上中风险因素（14-26分），综合风险等级上调一级
```

```
人机工程评分（每项 0-5）:
- 可调节性
- 腰椎支撑
- 座椅深度
- 扶手
- 显示器顶部与眼平齐（上沿 ≤ 眼高）
- 键盘/鼠标高度（肘 90°，腕中立）
```

检查数据结构（read-only）：

```bash
python3 - <<'PY'
import json
p = "data-example/occupational-health-tracker.json"
d = json.load(open(p))
print(list(d)[:10])
print("records:", len(d.get("assessments", d.get("records", []))))
PY
```

20-20-20 提醒（操作建议，非医疗处方）：

```text
每 20 分钟看 20 英尺外 20 秒；每 60-90 分钟起身 2-3 分钟。
```

## Jebakan

- **分值不是临床验证工具**：目录只含文档，不含所引 JSON 数据和自动命令；这些阈值是说明性规则，不能当职业病筛查结果、风险概率或法定标准。
- **未定义维度**: 倒班/劳损/压力若无评分规则，记 `unknown`，不要算假综合分。
- **数据点太少**: 少于 3 次记录不足以保证统计结论；趋势要标注 "样本少"。
- **相关性 ≠ 因果**: 颈痛与屏幕时间同升不能断言因果，只能提示假设。
- **模板"必查"不是普遍要求**: 筛查项目和频率由专业人员按暴露与个人状况决定。
- **健康数据敏感**: 最小化、限制访问；未经同意不得分享给雇主或第三方（含日志/报告）。
- **不要用于**: 诊断、适岗、雇佣、保险决定；急性健康危机转医疗服务。
- checkout `data-example/` 不存在时（只有文档）先明确告知，不要伪造读数。

## Rujukan

- references/asli.md — 评分细则、触发条件、模块与限制 (10 KB)

## Guardrail

- ❌ 不进行职业病诊断、不出具诊断证明、不替代工作场所健康监护、不预测疾病发展、不处理急性健康危机。
- ✅ 风险评分、症状追踪、人机工程建议、预警、记录保存（就医时参考）、关联分析。
- 输出必须标明评分为未验证的说明性规则，并建议由合格职业卫生专业人员复核。
- 不把个人健康数据写进共享文件；脱敏后再举例。

## Kriteria selesai

- [ ] 档案读取成功且记录数被报告；不足 3 次时明确标注。
- [ ] 每个已评估 domain 分数与等级可复算（列出原始维度值）。
- [ ] 未定义维度写 `unknown`，未参与综合分计算。
- [ ] 综合风险按 max + 上调规则得出，过程可见。
- [ ] 人机工程 0-5 评分与 3 条优先改进项给出。
- [ ] 医疗边界与"未验证评分"声明出现在输出中。

## Verifikasi

- 用同一份档案跑两次，分数与等级一致（稳定）。
- 构造一份缺 `break_frequency` 的档案：应得 `unknown` 而不是默认 0。

## Sumber

- https://www.osha.gov/etools/computer-workstations/checklists/evaluation
- https://assets.hse.ie/media/documents/NHSF_039_04_G2_Guidance_Document_for_Display_Screen_Equipment.pdf
- https://cphs.switchbc.ca/wp-content/uploads/2026/06/Ergonomic-Risk-Assessment-Computer-Workstation.pdf
- https://www.hseadvisor.ca/downloads/pdf/workplace-ergonomics-assessment-checklist.pdf
