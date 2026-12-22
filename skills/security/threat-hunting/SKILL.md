---
name: threat-hunting
description: "Use when hunting threats with testable hypotheses."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [security, blue-team, threat-hunting, detection, sigma, mitre-attack]
triggers:
  - "threat hunting hipotesis"
  - "bikin aturan deteksi sigma"
  - "tuning alert false positive"
dependencies: [sigma-cli, python3, jq]
metadata:
  hermes:
    category: security
    tags: [blue-team, hunting, detection-engineering]
    related_skills: [malware-analysis, digital-forensics, threat-intelligence]
---

# Threat Hunting & Detection Engineering

Hunting yang bisa dipertanggungjawabkan: mulai dari hipotesis yang bisa diuji, pilih data source,
tulis query, nilai hasil (confirmed/rejected/inconclusive), lalu ubah yang confirmed menjadi deteksi
yang di-tune. Hasil "tidak ditemukan" adalah hasil, asalkan data source-nya memang tercakup.

## When to use

- Perlu proaktif mencari aktivitas adversary yang belum memicu alert (bukan hanya menunggu alarm).
- Ada indikator baru (dari malware-analysis atau threat intel) yang harus diuji ke seluruh telemetri.
- Alert berisik dan perlu dituning atau diubah menjadi analitik yang lebih presisi.
- Bukan untuk: incident response aktif dengan kompromi terkonfirmasi (eskalasi ke `digital-forensics`);
  MR/DFIR legal; menjalankan simulasi serangan di produksi tanpa izin lab.

## Pagar & batas

- **Hipotesis dulu, query kemudian.** Tanpa hipotesis, ini hanya "scroll alert" dan tidak bisa dinilai.
- Hanya baca telemetri yang diizinkan; jangan mengekspor data pribadi ke luar ruang lingkup.
- Simulasi (Atomic Red Team) hanya di lab/lingkungan berizin, bukan di produksi.
- Jangan mengubah aturan deteksi produksi tanpa melalui review; usulan disimpan sebagai rule terpisah.
- Setiap klaim harus menyebut data source dan jendela waktu yang benar-benar tersedia.

## Langkah kerja

1. **Tulis hipotesis.** Format: "Jika adversary <TTP> pada <host>, maka kita melihat <observasi> di
   <data source>." Contoh: adversary memakai akses LSASS untuk credential dumping → handel akses
   proses ke `lsass.exe` dari proses tidak lazim (Sysmon Event ID 10 / EDR process access).
2. **Pilih data source.** Rujuk MITRE ATT&CK Data Sources (mis. DS0026 Active Directory, DS0015
   Application Log) dan data component-nya; catat apakah telemetri itu benar-benar di-ingest
   (bukan diasumsikan).
3. **Tentukan jendela & baseline.** Ambil 7-14 hari normal untuk membandingkan frekuensi; catat
   perubahan izin, jam kerja, dan host baru.
4. **Tulis query.** Mulai dari yang sederhana lalu persempit. Contoh Splunk (akses LSASS):
   `index=sysmon EventCode=10 TargetImage="*\\lsass.exe" | stats count by SourceImage, Computer | sort -count`.
   KQL setara: `DeviceEvents | where ActionType == "ProcessAccess" and FileName endswith "lsass.exe"`.
5. **Investigasi.** Untuk tiap hit: validasi proses induk, tanda tangan, jalur, user, dan apakah
   ada TTP lanjutan di host yang sama. Kelompokkan hit menjadi kasus, jangan satu per satu.
6. **Verdict.** `confirmed` (ada bukti aktivitas), `rejected` (false positive dengan alasan), atau
   `inconclusive` (data kurang). Tulis alasannya dan data source yang hilang.
7. **Jadikan deteksi.** Buat rule Sigma yang portabel (`logsource`, `detection`, `falsepositives`,
   `level`, `tags: attack.<technique_id>`), konversi dengan `sigma convert -t splunk rule.yml`,
   lalu uji dengan log historis dan catat FP yang tersisa.
8. **Tulis laporan singkat**: hipotesis, query, hasil, verdict, rule baru, dan rekomendasi visibilitas.

## Contoh

```yaml
# sigma: akses lsass mencurigakan (contoh kerangka; sesuaikan logsource)
title: Suspicious LSASS process access
logsource:
  category: process_access
  product: windows
detection:
  target:
    TargetImage|endswith: '\lsass.exe'
  suspicious:
    SourceImage|endswith:
      - '\powershell.exe'
      - '\rundll32.exe'
  condition: target and suspicious
falsepositives:
  - EDR/backup agents
level: high
tags:
  - attack.credential_access
  - attack.t1003.001
```

```bash
# konversi rule ke query SIEM
sigma convert -t splunk rule.yml
sigma convert -t sentinel rule.yml   # KQL untuk Microsoft Sentinel
```

## Edge case

- **Ingest delay / log gap:** query kosong bisa berarti belum masuk, bukan tidak ada aktivitas.
  Cek `index=_internal` atau statistik ingest sebelum menyimpulkan.
- **Zona waktu:** Splunk/KQL bisa memakai UTC vs lokal; set jendela eksplisit dan catat.
- **EDR tidak lengkap:** host tanpa agent membuat hipotesis tidak bisa diuji; tulis sebagai gap.
- **Baseline bergeser:** patch, aplikasi baru, atau musim libur mengubah normal. Bandingkan dengan
  periode setara, bukan selalu minggu lalu.
- **Nama data source ATT&CK berubah antar versi:** catat versi (mis. v16) dan ID komponen.
- **False positive dari tooling admin:** validasi dengan pemilik sistem sebelum eskalasi.

## Kriteria selesai

- [ ] Hipotesis tertulis dan dapat difalsifikasi.
- [ ] Data source + jendela waktu tersedia dan diverifikasi ada isinya.
- [ ] Query dan hasil tersimpan; verdict per kasus diberi alasan.
- [ ] Rule Sigma (bila confirmed) punya logsource, falsepositives, level, dan tag ATT&CK.
- [ ] Rekomendasi visibilitas/tuning konkret; tidak ada perubahan produksi tanpa review.

## Sumber

- Splunk — Hypothesis-Driven Hunting with the PEAK Framework:
  https://splunk.com/en_us/blog/security/peak-hypothesis-driven-threat-hunting.html (dibuka 2026-12-21) —
  tiga tipe hunt (hypothesis-driven, baseline, model-assisted).
- MITRE ATT&CK — Data Sources (v16): https://attack.mitre.org/versions/v16/datasources/
  (dibuka 2026-12-21) — data source dan data component (mis. DS0026, DS0015).
- MITRE ATT&CK — TTP-Based Threat Hunting training:
  https://attack.mitre.org/resources/learn-more-about-attack/training/threat-hunting/ (dicari 2026-12-21).
- Sigma CLI: https://github.com/SigmaHQ/sigma-cli (dicari 2026-12-21).
- Loop internal: `references/hunting-loop.md`.
