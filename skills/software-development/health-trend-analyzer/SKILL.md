---
name: health-trend-analyzer
description: "Use when analyzing health trends from daily logs."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Health trend analyzer

## When to use

- 用户说“最近健康状况有什么变化”“看一下我三个月的体重和症状趋势”。
- 有一段时间的体重、症状、用药、情绪、睡眠日志，需要趋势、相关性或显著变化报告。
- 用药或治疗调整前后要对比症状频率，或要一份能给医生看的 HTML 摘要。
- 用户询问“最近健康状况有什么变化”或需要趋势报告时使用。

## Alur

- **数据汇总**：生成JSON格式的分析结果
- **HTML模板渲染**：将数据注入HTML模板
- **ECharts图表配置**：配置6种交互式图表
- **保存文件**：保存为独立HTML文件
- **总体评估卡片**：关键指标一目了然
- **体重/BMI趋势图**：双Y轴折线图（体重 + BMI）
- **症状频率图**：颜色编码的柱状图（高频红/中频黄/低频绿）
- **药物依从性仪表盘**：总体依从率 + 各药物详情
- **化验结果趋势图**：多系列折线图 + 参考线
- **相关性热图**：热力图展示变量间相关性
- **情绪与睡眠面积图**：双Y轴面积图
- 核心功能

## Aturan kerja

- 需要分析一段时间内健康数据的趋势、相关性或显著变化时使用。
- 任务涉及体重、症状、用药、化验、情绪或睡眠等多维度随时间变化。
- 用户询问“最近健康状况有什么变化”或需要趋势报告时使用。
- **体重/BMI 趋势**：追踪体重和BMI随时间的变化，评估健康趋势
- **症状模式**：识别反复出现的症状、频率变化、潜在诱因
- **药物依从性**：分析用药规律，识别漏服模式和改善空间
- **化验结果趋势**：追踪生化指标变化（胆固醇、血糖、血压等）
- **情绪与睡眠**：关联情绪状态与睡眠质量，识别心理健康趋势
- **药物-症状相关性**：识别新药物是否与症状变化相关
- **生活方式影响**：关联饮食/睡眠与症状和情绪
- **治疗相关变化**：描述治疗与指标变化的时间关系，不能据此证明疗效或因果关系
- **周期-症状相关性**：女性健康追踪中的周期相关性
- **显著变化**：警告快速体重变化、新症状、药物变化
- **恶化模式**：早期识别健康状况下降
- **改善识别**：强调积极的健康变化
- **阈值提示**：仅使用有来源、适用于个人情境和单位的参考值；BMI不是急性危险或诊断阈值，不从累计辐射记录推断临床危险

Bukan untuk: diagnosis atau terapi (itu dokter; data lab pakai `function-health`, timbangan pakai `withings`); riwayat penyakit keluarga (`family-health-analyzer`); pemantauan metrik produksi (`observability-and-instrumentation`).

## 工作流

1. 读 `data/profile.json`（出生年、身高、单位）并确认日期范围；没有范围就不要开始聚合。
2. 列出并校验日志：每个文件必须有 `date`，数值字段可转 float；坏行单独报告，不静默丢弃。
3. 按天聚合：体重取日均（同一天多条 → 均值 + 条数），症状计数按日/周，用药依从率 = 已服 / 应服。
4. 计算趋势：周均线、7 日移动平均、Pearson 相关（只在 n ≥ 10 且两列无缺失时报告 r 与 p）。
5. 渲染独立 HTML：数据注入 + ECharts（6 类图表），字体/脚本走 CDN 或内联，离线可打开。
6. 对照原始记录抽查 2 个数字，再打开 HTML 看图表是否真的画出来。

## Perintah kunci

```
// 1. 个人档案（BMI、体重）
const profile = readFile('data/profile.json');

// 2. 症状记录
const symptomFiles = glob('data/symptoms/**/*.json');
const symptoms = readAllJson(symptomFiles);

// 3. 情绪记录
const moodFiles = glob('data/mood/**/*.json');
const moods = readAllJson(moodFiles);

// 4. 饮食记录
const dietFiles = glob('data/diet/**/*.json');
const diets = readAllJson(dietFiles);

// 5. 用药日志
const medicationLogs = glob('data/medication-logs/**/*.json');

// 6. 女性健康数据（如适用）
const cycleData = readFile('data/cycle-tracker.json');
const pregnancyData = readFile('data/pregnancy-tracker.json');
const menopauseData = readFile('data/menopause-tracker.json');

// 7. 过敏史
const allergies = readFile('data/allergies.json');

// 8. 辐射记录
const radiation = readFile('data/radiation-records.json');
```
```
function filterByDate(data, startDate, endDate) {
  return data.filter(item => {
    const itemDate = new Date(item.date || item.created_at);
    return itemDate >= startDate && itemDate <= endDate;
  });
}
```
```
// 皮尔逊相关系数
function pearsonCorrelation(x, y) {
  // 计算相关系数
  // 返回值范围：-1（负相关）到 1（正相关）
}

// 应用场景
- 药物开始日期 vs 症状频率
- 睡眠时长 vs 情绪评分
- 体重变化 vs 饮食记录
- 运动量 vs 情绪状态
```

## Perintah nyata (ganti pseudo `readFile`/`glob`)

```bash
python3 - <<'PY'
import glob, json
files = sorted(glob.glob("data/**/*.json", recursive=True))
print(len(files), "berkas JSON")
bad = []
for f in files:
    try:
        json.load(open(f))
    except Exception as e:
        bad.append((f, str(e)[:60]))
print("rusak:", bad or "-")
sample = json.load(open(files[0])) if files else {}
if isinstance(sample, list):
    sample = sample[0] if sample else {}
print("kunci contoh:", sorted(sample) if isinstance(sample, dict) else "-")
PY
```

Korelasi tidur–mood hanya bila pasangan hari ≥ 10:

```bash
python3 - <<'PY'
import glob, json
from scipy.stats import pearsonr

def load(pattern, key):
    rows = []
    for f in glob.glob(pattern, recursive=True):
        d = json.load(open(f))
        rows += d if isinstance(d, list) else [d]
    return {r["date"]: float(r[key]) for r in rows if key in r and "date" in r}

sleep = load("data/mood/**/*.json", "sleep_hours")
mood = load("data/mood/**/*.json", "mood_score")
days = sorted(set(sleep) & set(mood))
print(len(days), "hari berpasangan")
if len(days) >= 10:
    r, p = pearsonr([sleep[d] for d in days], [mood[d] for d in days])
    print(f"r={r:.2f} p={p:.3f}")
else:
    print("n < 10 → tidak melaporkan r")
PY
```

Cek HTML benar-benar memuat seluruh grafik:

```bash
grep -c "echarts.init" laporan.html   # harus = jumlah grafik yang direncanakan (6)
```

## Jebakan

- 同一天多条体重 → 直接取最后一条会让日均跳动；先聚合再画线。
- n 太小（< 10 对）仍报 `r`：数字看起来精确，其实没有意义；同时报 n。
- 把相关写成因果（“新药导致症状下降”）；只写时间关系（治疗相关变化），不写因果。
- 不同单位混用（kg/lb、cm/in）→ 曲线跳变；先归一到 profile 的单位。
- 缺失值当 0 填 → 依从率和均值都被拉低；缺失单独计数。
- 时区/跨日：23:30 的记录算哪一天要固定规则，并在报告里写明。
- 阈值用错人群（成人 BMI 对儿童/孕期不适用）；只引用来源和适用条件。

## Rujukan

- references/asli.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://www.cdc.gov/bmi/adult-calculator/ — rumus dan batas BMI dewasa (bukan ambang darurat).
- https://en.wikipedia.org/wiki/Pearson_correlation_coefficient — interpretasi r, syarat n, dan batas korelasi.
- https://www.cdc.gov/sleep/about/ — panduan durasi tidur per usia.
- https://www.who.int/news-room/fact-sheets/detail/healthy-diet — rujukan diet, gula/garam, dan porsi.
