---
name: fitness-analyzer
description: 'Use when analyzing workout logs and fitness trends.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Fitness analyzer

## When to use

- Menganalisis log olahraga (durasi, jarak, kalori, HR, beban/RPE) untuk tren mingguan atau bulanan.
- Menghitung progres lari, strength, atau endurance, dan mencari korelasi dengan data kesehatan lain (berat, tekanan darah, tidur).
- Menyusun ringkasan kebiasaan: hari aktif, distribusi intensitas, jenis latihan, konsistensi.
- Bukan untuk: diagnosis atau resep medis (arahkan ke dokter), perencanaan menu/nutrisi (pakai skill gizi terkait), atau membaca data wearable tanpa berkas/ekspor yang diberikan.

## Alur

- ✅ 运动量稳定增长，(+50%)
- ✅ 运动频率稳定，每周4天
- ✅ 休息日充足，恢复良好
- 📈 每周增加2次力量训练
- 📈 尝试不同运动类型避免单调
- 📈 适当增加高强度间歇训练(HIIT)
- ⚠️ 注意运动强度不宜过高，控制在中等强度为主
- ✅ 继续保持规律运动，每周5-7天
- ✅ 每次运动30-60分钟，中等强度
- ✅ 优先选择有氧运动（快走、慢跑、骑行）
- ⚠️ 避免憋气动作和突然爆发性运动
- **运动日志**

## Aturan kerja

- 需要分析运动记录、训练强度、运动习惯或健身进展时使用。
- 任务涉及跑步、力量训练、耐力或柔韧性等维度的趋势与改进建议。
- 需要把运动数据与其他健康模块做关联分析时使用。
- 运动量趋势（时长、距离、卡路里）
- 运动频率趋势（每周运动天数）
- 强度分布变化（低/中/高强度占比）
- 运动类型偏好变化
- 趋势方向（改善/稳定/下降）
- 变化幅度和百分比
- 趋势显著性
- 改进建议
- **跑步进步**：配速提升、距离增加、心率改善
- **力量训练进步**：重量增加、容量提升、RPE变化
- **耐力进步**：运动时长增加、距离延长
- **柔韧性进步**：关节活动度改善
- 开始值 vs 当前值

## Perintah kunci

```
# 运动趋势分析报告

## 分析周期
2025-03-20 至 2025-06-20（3个月）

## 运动量趋势

### 运动时长
- 趋势：⬆️ 上升
- 开始：平均120分钟/周
- 当前：平均180分钟/周
- 变化：+50%（+60分钟/周）
- 解读：运动量显著增加，表现优秀

### 卡路里消耗
- 趋势：⬆️ 上升
- 开始：平均960卡/周
- 当前：平均1440卡/周
- 变化：+50%
- 解读：运动消耗增加，有助于体重管理

### 运动距离
- 趋势：⬆️ 上升
- 开始：平均10公里/周
- 当前：平均20公里/周
- 变化：+100%
- 解读：耐力显著提升

## 运动频率

- 当前频率：4天/周
- 目标频率：4-5天/周
- 状态：✅ 达标
- 建议：保持当前频率

## 强度分布

| 强度 | 占比 | 变化 |
|------|------|------|
| 低强度 | 25% | +5% |
| 中等强度 | 55% | -10% |
| 高强度 | 20% | +5% |

**分析**：强度分布合理，中等强度占主导，符合有氧运动建议。

## 运动类型分布

| 运动类型 | 占比 |
|---------|------|
| 跑步 | 50% |
| 瑜伽 | 25% |
| 力量训练 | 25% |

**建议**：可以适当增加力量训练比例至30-40%。

## 洞察与建议

### 优势
1. ✅ 运动量稳定增长，(+50%)
2. ✅ 运动频率稳定，每周4天
3. ✅ 休息日充足，恢复良好

### 改进建议
1. 📈 每周增加2次力量训练
2. 📈 尝试不同运动类型避免单调
3. 📈 适当增加高强度间歇训练(HIIT)

### 警示
1. ⚠️ 注意运动强度不宜过高，控制在中等强度为主
```
```
# 运动与血压相关性分析

## 数据来源
- 运动数据：fitness-logs (2025-03-20 至 2025-06-20)
- 血压数据：hypertension-tracker (同期)

## 分析结果

### 相关系数
- 变量：每周运动时长 ↔ 收缩压
- 相关系数：r = -0.68
- 相关性强度：**中等负相关**（按下文阈值）
- 统计显著性：p < 0.01 **高度显著**

### 解读
运动时长与收缩压呈强负相关，意味着：
- 运动越多，血压越低
- r 值不提供每30分钟的血压变化量；没有回归模型、单位和置信区间时不报告这种效应

### 实践建议
1. ✅ 继续保持规律运动，每周5-7天
2. ✅ 每次运动30-60分钟，中等强度
3. ✅ 优先选择有氧运动（快走、慢跑、骑行）
4. ⚠️ 避免憋气动作和突然爆发性运动

### 医学参考
- AHA声明：规律有氧运动可降低收缩压5-7 mmHg
- 示例数据不是用户的实际结果，不能归因于运动或宣称治疗效果。
```
```
# 跑步进步追踪

## 分析周期
2025-01-01 至 2025-06-20（6个月）

## 配速进步

| 指标 | 开始 | 当前 | 改善 |
|------|------|------|------|
| 平均配速 | 7:30 min/km | 6:00 min/km | +20% ⬆️ |
| 最快配速 | 7:00 min/km | 5:30 min/km | +22% ⬆️ |
| 5公里用时 | 37:30 | 30:00 | +20% ⬆️ |

**趋势**：配速持续稳定提升，进步显著！

## 距离进步

| 指标 | 开始 | 当前 | 改善 |
|------|------|------|------|
| 最长单次距离 | 3 km | 12 km | +300% ⬆️ |
| 月度总距离 | 40 km | 86 km | +115% ⬆️ |
| 平均距离 | 5 km | 6 km | +20% ⬆️ |

**趋势**：耐力大幅提升，可以完成更长距离。

## 心率改善

| 指标 | 开始 | 当前 | 改善 |
|------|------|------|------|
| 静息心率 | 78 bpm | 72 bpm | -6 bpm ⬇️ |
| 相同配速心率 | 155 bpm | 145 bpm | -10 bpm ⬇️ |

**分析**：心肺功能显著改善，相同配速下心率降低。

## 里程碑

- ✅ 2025-03-15：首次完成5公里跑
- ✅ 2025-05-20：首次完成10公里跑
- ✅ 2025-06-10：配速突破6:00 min/km

## 下一步目标

- 🎯 完成半程马拉松（21公里）
- 🎯 配速提升至5:30 min/km
- 🎯 尝试间歇训练提升速度
```

## Rujukan

- references/asli.md

## Alur kerja

1. Tetapkan periode dan sumber data: JSON/CSV ekspor (kolom minimal `date`, `type`, `duration_min`; opsional `distance_km`, `calories`, `hr`, `rpe`). Angka contoh di bagian bawah bukan data user — jangan disalin sebagai hasil.
2. Normalisasi: tanggal ISO, satu baris satu sesi, buang duplikat; metrik yang absen dibiarkan `null`, jangan diisi 0.
3. Agregasi mingguan: total durasi, jarak, kalori, jumlah hari aktif; bandingkan paruh awal vs paruh akhir periode.
4. Komposisi intensitas (dari RPE/HR: rendah/sedang/tinggi) dan distribusi jenis latihan.
5. Progres per jenis: pace (`durasi/jarak`), volume beban, atau e1RM — nilai awal vs akhir, persen, jumlah sesi.
6. Korelasi: butuh ≥8 pasangan; hitung Pearson/Spearman + p-value; laporkan `r`, `n`, `p`; tanpa regresi jangan sebut perubahan per unit.
7. Tulis laporan dengan struktur di bawah, cantumkan periode, jumlah sesi, dan sumber berkas.

## Perintah nyata

```bash
# 1) cek bentuk data dan ringkasan bulanan
python3 - <<'PY'
import json
rows = json.load(open("data/fitness-logs.json"))
print("sesi:", len(rows), "kolom:", sorted(rows[0]))
month = {}
for r in rows:
    month.setdefault(r["date"][:7], []).append(r.get("duration_min") or 0)
for m in sorted(month):
    print(m, "sesi:", len(month[m]), "menit:", sum(month[m]), "rata2:", round(sum(month[m])/len(month[m]), 1))
PY

# 2) pace: buang pembagi nol, pakai median agar tahan outlier
python3 - <<'PY'
import json, statistics as st
rows = json.load(open("data/fitness-logs.json"))
paces = [r["duration_min"] / r["distance_km"] for r in rows
         if r.get("type") == "run" and (r.get("distance_km") or 0) > 0]
print("n=%d median_pace=%.2f min/km" % (len(paces), st.median(paces)))
PY

# 3) korelasi mingguan vs tekanan darah (minimal 8 pasangan)
python3 - <<'PY'
import json
from scipy.stats import pearsonr, spearmanr
d = json.load(open("data/correlate.json"))
x = [p["week_minutes"] for p in d]; y = [p["systolic"] for p in d]
print("n=%d pearson r=%.2f p=%.4f" % (len(x), *pearsonr(x, y)))
print("spearman rho=%.2f p=%.4f" % spearmanr(x, y))
PY
```

## Jebakan

- Jangan menyalin angka contoh di dokumen ini sebagai hasil user; setiap angka harus berasal dari berkas dengan periode jelas.
- Salah tanggal (UTC vs lokal) menggeser sesi ke minggu berbeda; pakai satu zona dan konsisten.
- Membagi total dengan jumlah hari kalender menurunkan rata-rata; bagi dengan jumlah sesi atau hari aktif.
- Outlier (satu sesi 300 menit) menggeser mean; laporkan median atau sebut outlier secara eksplisit.
- Korelasi bukan sebab-akibat: r saja tidak memberi "mmHg per menit"; butuh model regresi + interval kepercayaan.
- Nilai absen jangan diubah jadi 0; pace dengan jarak 0 harus dibuang, bukan dibagi.
- RPE dan HR maksimum berbeda antar orang; bandingkan hanya dalam satu user/periode.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://www.who.int/news-room/fact-sheets/detail/physical-activity — rekomendasi aktivitas fisik mingguan.
- https://www.heart.org/en/healthy-living/fitness/fitness-basics/aha-recs-for-physical-activity-in-adults — target durasi/intensitas AHA.
- https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html — penggunaan `pearsonr` dan nilai p.
