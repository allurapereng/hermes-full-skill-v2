---
name: family-health-analyzer
description: "Use when analyzing family disease history for a report."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Family health analyzer

Analisis riwayat kesehatan keluarga ( keluarga sedarah ) dari satu berkas data
bersama menjadi laporan teks/HTML: pola keluarga, usia onset, bagan silsilah,
dan daftar pertanyaan untuk dokter atau konselor genetik.

## When to Use

- 需要分析家族病史、遗传风险或家庭层面的健康模式时使用。
- 任务涉及家庭健康报告、家族聚集性疾病识别或预防建议生成。
- 需要把多个家庭成员的健康数据汇总后做趋势或风险评估。
- When the user says "家庭健康报告", "家族病史分析", "遗传风险评估", "家庭健康趋势".
- Bukan untuk: diagnosis individu atau resep pengobatan; bukan untuk interpretasi
  hasil lab/genomik mentah (pakai `function-health` untuk biomarker, `wellness`
  untuk kebiasaan). Bukan untuk data rekam medis pasien yang belum consented.

## Alur kerja

1. **Muat data** dari `data/family-health-tracker.json` (主数据文件). 集成模块数据
   dibaca dari field yang sama; jangan menggabungkan data tanpa ID keluarga.
2. **Validasi**: setiap anggota punya relasi (relationship), jenis kelamin,
   daftar kondisi dengan `age_of_onset` (null bila tidak diketahui).
3. **家族聚集性分析** — hitung kondisi yang muncul ≥2 anggota dalam garis darah;
   catat generasi dan jalur (paternal/maternal).
4. **遗传模式识别** — tandai pola yang konsisten dengan autosomal dominant,
   autosomal recessive, X-linked, atau multifaktorial; tulis sebagai *hipotesis
   untuk ditanyakan*, bukan vonis.
5. **Usia onset** — catat per kondisi. Ambang "早发" mengikuti penyakit dan
   pedoman terverifikasi (mis. kanker payudara <50 hanya bila pedoman setempat
   menyebutnya); **jangan menetapkan 50 tahun untuk semua penyakit**.
6. **Visualisasi** — 家谱树 (ECharts tree), 已知病史分布图 (hanya distribusi
   riwayat yang dilaporkan — **不得标成个人遗传风险概率**), 疾病分布饼图,
   预防建议时间线.
7. **Keluaran** — 文本报告 (简洁版) via command line; HTML report (完整版) dengan
   grafik. Selalu sertakan缺失信息 yang eksplisit (tidak dianggap negatif).
8. **Disclaimer** tetap di akhir laporan.

## Perintah nyata

```bash
# ringkasan teks
python3 - <<'PY'
import json
d = json.load(open("data/family-health-tracker.json"))
people = d.get("members", d if isinstance(d, list) else [])
for p in people:
    print(p.get("name"), p.get("relationship"), p.get("conditions", []))
PY

# cari kondisi yang muncul di >=2 anggota garis darah
python3 - <<'PY'
import json, collections
d = json.load(open("data/family-health-tracker.json"))
people = d.get("members", [])
c = collections.Counter()
for p in people:
    for cond in p.get("conditions", []):
        c[cond.get("name") if isinstance(cond, dict) else cond] += 1
print([k for k, v in c.items() if v >= 2])
PY

# perintah yang dirujuk skill asal
/family report
/family risk
```

Format entri risiko yang dipakai laporan:

```json
{
  "category": "screening",
  "action": "定期血压监测",
  "frequency": "由医生依据实际情况确定",
  "start_age": null,
  "priority": "high"
}
```

## Aturan kerja

- 遗传风险评估: tampilkan sebagai pola keluarga + pertanyaan, bukan probabilitas
  individu. Jangan mengarang angka risiko.
- 缺失信息 ditulis eksplisit; jangan menyimpulkan "tidak ada riwayat" dari data kosong.
- Sumber setiap klaim: 本人确认／医疗记录／待核实.
- 已知一级亲属病史：按疾病、关系和发病年龄逐条列出.
- 后续：向医生或遗传咨询师提出待评估问题，不输出发病概率.
- Data anggota keluarga adalah data sensitif: jangan kirim ke layanan eksternal
  tanpa izin; simpan lokal.

## Jebakan

- **Menyamakan "early onset" dengan 50 tahun** untuk semua penyakit — salah; ikuti
  pedoman penyakit spesifik.
- **Menggambar bagan sebagai "risiko genetik"** padahal hanya riwayat yang dilaporkan.
- **Menghitung kondisi pada pasangan/affinal** sebagai garis darah; filter relationship.
- **Data hilang dianggap negatif** — hasil analisis jadi terlalu optimistis.
- **Menggabungkan dua keluarga** tanpa ID; pola jadi bias.
- **JSON tidak konsisten** (kondisi string vs objek) membuat counter salah; normalisasi dulu.

## Verifikasi

- Jalankan ringkasan dua kali pada berkas yang sama; hitungan kondisi identik.
- Setiap kondisi ber-≥2 anggota muncul di laporan dengan relasi dan usia onset.
- Bagan tidak menyebut "probabilitas"; disclaimer ada di akhir.
- Uji berkas dengan anggota tanpa kondisi; harus melaporkan data hilang, bukan nol risiko.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md

## Sumber

- https://www.cdc.gov/family-health-history/ — definisi dan kegunaan riwayat kesehatan keluarga.
- https://www.cdc.gov/family-health-history/resources/index.html — alat dan sumber pengumpulan.
- https://archive.cdc.gov/www_cdc_gov/family-health-history/php/mfhp-algorithms/index.html — algoritma My Family Health Portrait (batas interpretasi).
