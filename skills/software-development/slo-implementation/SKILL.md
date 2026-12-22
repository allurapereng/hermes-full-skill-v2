---
name: slo-implementation
description: 'Use when defining SLOs, error budgets and burn alerts.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [sre, slo, sli, error-budget, prometheus, alerting]
triggers:
  - mendefinisikan target keandalan layanan (SLO) dan indikatornya (SLI)
  - menghitung error budget dan burn rate
  - membuat alert berbasis burn rate yang tidak bising
dependencies:
  - data metrik request (Prometheus/OpenTelemetry atau query setara)
  - akses ke aturan alerting dan dashboard
  - kesepakatan pemilik layanan + kebijakan error budget
metadata:
  hermes:
    category: software-development
    tags: [sre, slo, sli, error-budget, prometheus, alerting]
---

# SLO implementation — target keandalan yang bisa diukur

Urutan konsep: **SLA** (kontrak ke pelanggan) → **SLO** (target internal) →
**SLI** (pengukuran aktual, good events / eligible events). SLO tanpa SLI
yang jelas hanya slogan. Semua contoh memakai layanan request-driven dan
sintaks Prometheus, tetapi pendekatannya berlaku umum.

## When to use

- Perlu menetapkan SLO (mis. 99,9% keberhasilan per 30 hari) untuk layanan
  yang menghadap pengguna.
- Ingin menghitung error budget terpakai dan burn rate dari data request.
- Perlu merancang alert multi-window (page vs ticket) yang presisi.
- Menyusun kebijakan error budget: kapan fitur dibekukan, kapan rilis
  dipercepat.

**Bukan untuk:** alert berbasis CPU/disk tanpa hubungan ke pengguna; memilih
target SLA komersial (itu keputusan bisnis/legal); dashboard tanpa aturan
alert; layanan tanpa traffic yang cukup untuk mengukur fraksi (lihat edge
case); mengganti observability dasar (log/trace).

## Langkah kerja

1. Definisikan SLI: tulis journey, populasi event yang eligible, definisi
   good event, target, window, dan pemilik. Contoh availability:

```promql
sum(rate(http_requests_total{status!~"5.."}[28d]))
/
sum(rate(http_requests_total[28d]))
```

   Latensi di bawah ambang (perhatikan `le` bucket + `_count`):

```promql
sum(rate(http_request_duration_seconds_bucket{le="0.5"}[28d]))
/
sum(rate(http_request_duration_seconds_count[28d]))
```

2. Tetapkan SLO dan hitung error budget:
   `budget = total × (1 − target)`, `burn rate = (bad/total) / (1 − target)`.
   Contoh dari `references/error-budget.md`: total 100.000, target 0,999,
   bad 50 → budget 100 event, terpakai 50%, burn 0,5. Tanpa traffic tidak
   ada burn terukur — jangan bagi nol.

3. Pilih alert. Jangan memakai ambang error-rate mentah; gunakan burn rate
   dengan beberapa window (SRE Workbook bab 5). Rekomendasi awal:

| Konsumsi budget | Window | Burn rate | Notifikasi |
|---|---|---|---|
| 2% | 1 jam | 14,4 | Page |
| 5% | 6 jam | 6 | Page |
| 10% | 3 hari | 1 | Ticket |

```yaml
# page
expr: (
  job:slo_errors_per_request:ratio_rate1h{job="myjob"} > (14.4*0.001)
  or
  job:slo_errors_per_request:ratio_rate6h{job="myjob"} > (6*0.001)
)
severity: page
---
# ticket
expr: job:slo_errors_per_request:ratio_rate3d{job="myjob"} > 0.001
severity: ticket
```

   Untuk SLO 99,9%, `0.001` adalah error budget ratio (1 − 0,999).

4. Tulis kebijakan error budget: siapa yang memutuskan pembekuan rilis saat
   budget habis, bagaimana exception dicatat, dan kapan SLO ditinjau.

5. Verifikasi aturan: uji dengan data historis yang diketahui (mis. insiden
   yang menghabiskan 5% budget dalam 6 jam harus memicu page), dan pastikan
   window pendek + panjang memakai data source yang sama.

6. Tinjau berkala: SLO yang terlalu ketat memicu alert sia-sia; terlalu longgar
   tidak menangkap regresi. Catat keputusan dan ubah dalam changelog SLO.

## Contoh

Layanan dengan SLO 99,9%/30 hari: burn 1 berarti menghabiskan budget tepat
dalam 30 hari pada error rate 0,1%. Kelipatan burn = kelipatan error rate
(14,4× → 1,44% error). Proyeksi kasar: `sisa_hari = sisa_fraksi × window_hari
/ burn`; burn 0 berarti tidak ada estimasi kehabisan; budget negatif berarti
sudah habis. Ini bukan ramalan bila traffic/kerusakan berubah.

## Edge case

- Layanan traffic rendah: window 1 jam bisa kosong atau terlalu bising; pakai
  window lebih panjang atau alert berbasis ticket, dan pertimbangkan alert
  berbasis event yang lebih jarang.
- Client error (4xx) biasanya bukan error SLO kecuali journey memang
  menghitungnya; retry dan timeout dependensi harus didefinisikan eksplisit.
- Persentil (p99) bukan fraksi request di bawah ambang — jangan
  mempertukarkannya diam-diam. Fraksi membutuhkan bucket `le` + `_count`.
- Tanpa telemetry ≠ sehat: bedakan "tidak ada traffic" dari "data hilang".
- Scope service vs tenant harus konsisten; jangan mencampur keduanya.
- SLO 100% tidak realistis dan membuat budget nol; pilih target yang bisa
  dipertahankan dan biayanya masuk akal.
- Alert berbasis durasi tetap tidak skalabel (outage 100% dan 0,2% sama-sama
  terdeteksi setelah 1 jam) — itulah alasan burn rate.

## Guardrail

- Jangan mengklaim SLO tercapai tanpa query dan data yang bisa direproduksi.
- Jangan menyalin angka 14,4/6/1 tanpa menyesuaikan target SLO dan baseline
  page load layanan.
- Jangan memakai SLO sebagai SLA kontrak; SLA butuh konsekuensi hukum/bisnis.
- Jangan menutup alert dengan menaikkan ambang setelah insiden tanpa
  memeriksa apakah SLO atau SLI-nya yang salah.
- Selalu nyatakan periode window dan definisi good event di dokumen.

## Kriteria selesai

- SLI (populasi, good event, window, owner) terdokumentasi dan tervalidasi
  pada sampel request nyata.
- SLO + error budget policy tertulis; rumus burn rate dihitung.
- Aturan alert multi-window terpasang dan diuji dengan minimal satu insiden
  historis (page) dan satu kondisi normal (tidak bunyi).
- Query disimpan beserta data source-nya.

## Sumber

- https://sre.google/workbook/alerting-on-slos/ — bab 5: burn rate, tabel window 2%/1j, 5%/6j, 10%/3h
- `references/error-budget.md` — aritmetika budget, burn, proyeksi
- `references/slo-definitions.md` — definisi SLI, good event, batasan
