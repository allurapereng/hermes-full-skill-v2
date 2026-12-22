---
name: cline-pilot
description: 'Use when delegating coding tasks to the Cline CLI.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Cline pilot

## When to use

- User memberi tugas coding yang dieksekusi Cline CLI (tulis test, refactor, fix bug, laporan).
- Proyek baru belum punya clinerules/memory-bank dan perlu inisialisasi aturan Cline.
- Perlu menjalankan tugas Cline panjang di latar sambil melaporkan progres ke user.
- Perlu menjaga disiplin orchestrator: hanya baca, semua aksi kode lewat Cline.

- Bukan untuk: mendelegasikan ke CLI agen lain (`claude-code`, `codex`, `opencode`), atau kerja manual di TUI Cline.

## Alur

- 把用户的任务准确转达给 Cline（背景 + 约束一条不丢）
- 学习并复用【该标签类项目】下用户的指令风格、推进习惯、批准粒度
- 把 Cline 的决策点/产出/报错压缩成用户能拍板的汇报
- 工程是 git 仓库且已切到任务分支
- **首次使用或 local-config.md 不存在时**：问用户三件事并写入该文件——用哪个 python/conda 环境、工具链（java/node 等）怎么到 PATH、任务分支名。
- **代码工程类操作一律由 cline 完成**：编排者与任何 skill（含 cline-pilot 自身）对目标代码工程**只允许读**，禁止直接执行/修改任何代码内容（写文件、改文件、删文件、build、run、test、commit、回滚、环境变更都不许）；代码侧一切动作写进任务书由 cline 实例执行，编排侧只读硬证据验收
- **删除/回滚类指令必须先经用户审核**：调度 cline 发出任何删除（rm/删文件/删目录/删分支/删 tag）或回滚（reset/revert/checkout 覆盖/版本回退）性质的指令前，先向用户反馈、得到确认后才可发；其余非破坏性指令不逐条审批
- **编排侧可写文件范围仅限本技能目录及子目录**（`~/.hermes/skills/cline-pilot/`，已 .gitignore、永不提交），且仅允许写：修改计划与完成情况记录、进程 pid 台账及说明、技能维护文档；此范围/用途之外（含 /tmp、代码工程）一律不写，任务书改为内联进 cline 命令行或写 skill 目录内
- **本纪律优先级最高**：与其他规则、旧习惯、任务书、自动化（cron/子代理/脚本）冲突时以本纪律为准
- **任务书粒度铁律（写任务书前自检）**：必须具体到——①工程绝对路径 + 模块名；②生产类包全限定名；③接口↔实现对应关系；④要覆盖的具体方法名与端点路径；⑤测试类目标文件完整路径；⑥协作类全限定名（@Mock 清单）。缺任何一条 → 不合格，先补粒度再发
- **任务书内嵌"每类动作清单"**（读该类 → 写该测试类 → 覆盖方法/端点 → 单类验证命令），禁止只写"补完该模块测试"粗粒度指令
- 粒度不足 = **调度方（编排者）责任**，处理 = 重写任务书重发，禁止 kill 当前会话换会话（除非已到上下文临界）

## Aturan kerja

- `<support-root>/references/local-config.md`
- `<support-root>/references/project-profiles.md`
- `<support-root>/references/decision-log.md`
- 用户下达任何需要在 Cline CLI 里执行的编码任务（写测试/重构/修 bug/出报告）
- 新项目冷启动：工程还没有 clinerules/memory-bank，需按 Cline 最佳实践初始化（见“冷启动流程”）
- 需要在后台驱动 Cline 长任务并汇报进度
- **不适用**：用户自己在 Cline TUI 里手工操作；非 Cline 的 agent（用 claude-code/codex/opencode 技能）
- 按 local-config.md 的启动模板执行（含脏 CONDA 栈清理）
- 自检：python 指向指定环境 ／ 工具链版本 ／ `git branch --show-current` = 任务分支
- conda 启动报错长文 = 初始化噪音，以最终 `env=<name>` 为准
- **已配置** → 核对与模板一致后直接进下一步
- **未配置** → 推荐用户配置到全局（跨工程生效）：Cline 设置→自定义指令，粘贴 `assets/global-memory-bank-prompt.md`（英文用户/英文工程用 `global-memory-bank-prompt.en.md`）全文；给用户完整操作话术
- **用户暂不全局配置也要开工** → 降级为**注入模式**：把所选语言版提示词全文直接写进本次 prompt 上下文，**然后再接 `active memory bank`**（顺序不可反过来）
- **A 分支（全新工程，无代码）**：规则内容只能来自用户——按手册清单逐维度问齐（六文件：projectbrief/productContext/techContext/systemPatterns/activeContext/progress），用户没答的标“待确认”，**禁止编造**
- **B 分支（存量代码）**：Cline 扫描现有代码为基准落规则文件，用户背景信息覆盖时以用户为准，代码看不出且用户没说→标“待确认”
- 共同要求：只建规则/记忆文件，**禁止改业务代码**；一次性汇报后止步

## Perintah kunci

```
cd 仓库 && cline --json "$(cat ~/.hermes/skills/cline-pilot/scratch/task.md)"   # 后台 + 完成通知（terminal background=true notify=true）
# 任务书短也可内联：cline --json "active memory bank\n..."
# 任务书内不得含删除/回滚指令（先经用户审核才单独发）
# 常用限制参数：--retries 6（默认）／ -t <秒> 超时 ／ --thinking high 仅疑难 ／ --compaction agentic（默认）
# 长/隔夜： -z 后台hub  ／ 续跑： --id <session-id> "继续..." ／ 收紧审批： --auto-approve false
```
```
python3 scripts/session_report.py            # 最新会话 + 当前目录证据
python3 scripts/session_report.py 15 /path/to/repo
```
```
【Cline 决策点】<一句话场景>
 1) …（后果一句话）
 2) …（后果一句话）
Cline 建议：X（理由）
我的倾向：Y（有已学偏好则写依据；无则写“无先例”）
```

## Rujukan

- references/asli.md
- references/cold-start.md
- references/decision-log.example.md
- references/local-config.example.md
- references/project-profiles.example.md
- scripts/session_report.py

## Jebakan

- Tanpa `references/local-config.md`, prompt memakai env python/PATH/branch yang salah — tanyakan tiga hal (env, toolchain, branch) dan tulis dulu.
- Taskbook di luar direktori skill melanggar batas tulis orchestrator; tulis inline di perintah atau di `scratch/task.md` dalam skill dir.
- `conda` mencetak banner panjang saat start: itu noise inisialisasi, patokan akhirnya `env=<name>`.
- Taskbook kurang granular adalah tanggung jawab penyusun; tulis ulang lalu kirim lagi, jangan kill sesi (kecuali konteks hampir penuh).
- `cline --json` di latar butuh `notify=true`; tanpa itu tidak ada aba-aba selesai.
- Sesi panjang: `--compaction agentic` (default), atau lanjutkan dengan `--id <session-id> "..."`.
- Verifikasi dari keluaran `scripts/session_report.py`, bukan hanya exit code.

## Sumber

- https://docs.cline.bot/ — dokumentasi Cline (CLI, aturan, alur kerja).
- https://docs.cline.bot/features/memory-bank — format memory bank yang dipakai untuk cold start.
- https://github.com/cline/cline — sumber dan rilis CLI (`--json`, `--id`, `--retries`).
- https://github.com/cline/cline/tree/main/docs — README/opsi baris perintah versi repo.

## Verifikasi

- Jalankan `scripts/session_report.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
