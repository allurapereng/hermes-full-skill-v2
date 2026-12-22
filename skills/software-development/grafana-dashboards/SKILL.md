---
name: grafana-dashboards
description: "Use when building or provisioning Grafana dashboards."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [grafana, dashboard, prometheus, provisioning, observability]
triggers: ["create Grafana dashboard", "Grafana dashboard JSON", "provision Grafana dashboard", "Prometheus metrics dashboard", "SLO dashboard Grafana"]
dependencies: ["Grafana instance dan token/akses", "Prometheus/Loki datasource", "jq/curl untuk validasi dan provisioning"]
metadata:
  hermes:
    category: software-development
    related_skills: ["grafana-dashboards", "assess-observability-health", "connect-observability"]
---

# Grafana dashboards

## When to use

- Membuat dashboard produksi untuk metrik Prometheus, SLO, infrastruktur, atau KPI bisnis.
- Menyusun/mereview JSON dashboard, variabel, threshold, unit, dan tata letak panel.
- Mem-provision dashboard sebagai kode (file JSON/YAML, GitOps) atau mengunggah lewat API.
- **Bukan untuk:** mengonfigurasi alert rule/routing (gunakan dokumentasi alerting terpisah), analitik BI non-Grafana, atau mengubah datasource tanpa izin.

## Alur

1. **Tentukan pertanyaan dan metode** — untuk layanan pakai RED (Rate, Errors, Duration); untuk resource pakai USE (Utilization, Saturation, Errors); untuk layanan pengguna bisa juga Four Golden Signals (Latency, Traffic, Errors, Saturation). Dashboard alerting sebaiknya berorientasi gejala (RED), bukan penyebab.
2. **Mulai dari template** komunitas Grafana atau dashboard mapan; hindari menyalin tanpa memeriksa query dan datasource.
3. **Struktur layar**: baris atas angka kritis (stat), lalu tren waktu (time series), lalu detail (table/heatmap). Beri nama panel konsisten, deskripsi panel, unit yang benar, dan warna yang konsisten.
4. **Variabel** untuk datasource, instance, namespace, atau interval; jangan hardcode UID datasource bila bisa dihindari.
5. **Atur time range** default (mis. Last 6 hours), threshold warna yang bermakna, dan legend/unit.
6. **Validasi JSON** dengan `jq`; cek `uid` unik, `schemaVersion`, dan setiap `id` panel unik.
7. **Provision atau unggah** lewat file provisioning atau API; uji pada beberapa rentang waktu dan datasource berbeda.
8. **Verifikasi** tidak ada panel "No data" yang tidak disengaja, query kembali dalam waktu wajar, dan hasil angka cocok dengan query Prometheus langsung.

## Contoh panel

```json
{
  "type": "stat",
  "title": "Total Requests",
  "targets": [{ "expr": "sum(http_requests_total)" }],
  "options": {
    "reduceOptions": { "values": false, "calcs": ["lastNotNull"] },
    "orientation": "auto",
    "textMode": "auto",
    "colorMode": "value"
  },
  "fieldConfig": {
    "defaults": {
      "thresholds": {
        "mode": "absolute",
        "steps": [
          { "value": 0, "color": "green" },
          { "value": 80, "color": "yellow" },
          { "value": 90, "color": "red" }
        ]
      }
    }
  }
}
```

```json
{
  "type": "graph",
  "title": "CPU Usage",
  "targets": [{
    "expr": "100 - (avg by (instance) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100)"
  }],
  "yaxes": [
    { "format": "percent", "max": 100, "min": 0 },
    { "format": "short" }
  ]
}
```

## Perintah nyata

```bash
# cek Grafana hidup dan token
curl -fsS -H "Authorization: Bearer $GRAFANA_TOKEN" "$GRAFANA_URL/api/health" | jq

# validasi JSON lokal sebelum dikirim
jq empty dashboard.json && jq -r '.uid, .schemaVersion, (.panels|length)' dashboard.json

# unggah dashboard lewat API
jq -n --argjson d "$(cat dashboard.json)" '{dashboard:$d, overwrite:true, folderUid:"ops"}' \
  | curl -fsS -X POST "$GRAFANA_URL/api/dashboards/db" \
      -H "Authorization: Bearer $GRAFANA_TOKEN" \
      -H "Content-Type: application/json" --data-binary @-
```

Provisioning file biasanya di `/etc/grafana/provisioning/dashboards/*.yaml` dengan path folder berisi JSON; pastikan `uid` stabil agar update tidak menduplikasi dashboard.

## Jebakan

- `uid` dashboard berubah = dashboard duplikat; tetapkan `uid` eksplisit dan gunakan `overwrite: true` hanya saat memang menimpa.
- `schemaVersion` terlalu baru bisa ditolak Grafana lama; samakan dengan versi instance.
- Panel `id` duplikat merusak layout; `jq` dapat memeriksa.
- Query `rate()` butuh rentang; jangan memakai counter mentah untuk rate.
- Jangan hardcode datasource UID yang berbeda antar lingkungan; gunakan variabel atau provisioning.
- Threshold warna bukan pengganti SLO; pastikan ambang punya alasan operasional.
- Jangan menganggap dashboard tanpa data berarti sistem sehat — bisa jadi query/datasource salah.

## Verifikasi

- Jalankan ulang unggah/provision 2×; jumlah dan UID dashboard tetap sama (idempoten).
- Bandingkan minimal satu panel dengan query Prometheus langsung pada timestamp sama.
- Uji rentang 1 jam, 6 jam, dan 7 hari; tidak boleh error parsing.
- Uji negatif: JSON dengan `uid` duplikat/`id` panel duplikat harus terdeteksi sebelum dikirim.

## Rujukan

- references/asli.md
- references/dashboard-design.md

## Sumber

- https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/best-practices — RED/USE, Four Golden Signals, panduan dashboard.
- https://grafana.com/docs/grafana/latest/administration/provisioning — provisioning dashboard/datasource sebagai kode.
- https://grafana.com/tutorials/provision-dashboards-and-data-sources — tutorial provisioning dan GitOps.
