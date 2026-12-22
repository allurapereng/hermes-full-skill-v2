---
name: claude-monitor
description: 'Use when Claude Code or the host feels slow.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [claude-code, monitoring, performance, psutil, otel, troubleshooting]
triggers:
  - keluhan "claude code lento", "travando", lag, atau lambat
  - ingin tahu CPU/RAM/browser/disk yang membebani host
  - ingin memantau pemakaian token & biaya Claude Code (OTel /usage)
dependencies:
  - python3 >= 3.9
  - psutil (pasang versi pinned di venv terisolasi)
  - akses ke mesin tempat Claude Code berjalan
metadata:
  hermes:
    category: software-development
    tags: [claude-code, monitoring, performance, psutil, otel, troubleshooting]
---

# Claude monitor — diagnosis performa Claude Code dan host

Dua lapis: (1) skrip lokal membaca CPU, RAM, proses browser, disk, dan
latensi ke `api.anthropic.com` dalam ~3 detik lalu menyebut satu gargalo utama;
(2) telemetry resmi Claude Code (OpenTelemetry) untuk token/biaya sesi.
Skrip membutuhkan `psutil`; tanpa itu ia berhenti dengan pesan jelas.

## When to use

- Pengguna bilang Claude Code "lento", "travando", "lagado", "lag", atau
  komputer terasa lambat saat memakai Claude Code.
- Sesi/percakapan lambat dimuat, jawaban Claude lama, atau penggantian sesi
  terasa berat.
- Ingin melihat apakah browser (Chrome/Edge/Firefox/Brave/Opera/Vivaldi) yang
  memakan RAM/proses, atau disk/net yang jadi penyebab.
- Perlu baseline berkala (`monitor.py`) atau cek konektivitas API
  (`api_bench.py`).
- Ingin mengukur pemakaian token dan biaya Claude Code lewat telemetry/`/usage`.

**Bukan untuk:** menaikkan kuota model atau mengganti model (lihat
konfigurasi model); mendiagnosis bug aplikasi yang diuji dengan Claude Code;
mengukur latensi jaringan umum (pakai traceroute/ping) — skrip hanya menguji
endpoint API; memantau biaya tim lintas mesin (gunakan OTel collector pusat).

## Langkah kerja

1. Pastikan dependensi ada di venv terisolasi yang sudah ditinjau:

```bash
python3 -c "import psutil; print(psutil.__version__)"
# bila hilang: buat venv, lalu pip install psutil==<versi pinned>
```

2. Diagnosis cepat:

```bash
python3 "$SKILL_DIR/scripts/health_check.py"
python3 "$SKILL_DIR/scripts/health_check.py" --browsers-detail
python3 "$SKILL_DIR/scripts/health_check.py" --json
python3 "$SKILL_DIR/scripts/health_check.py" --quick   # tanpa tes jaringan
```

   Output menyebut status umum, gargalo utama, masalah, aksi, dan angka kunci
   (CPU per core, RAM, browser, Claude, disk, latency). Untuk mesin ini
   contoh nyata: RAM 4,8/15,6 GB (31%), browser 103 proses/8,5 GB → klasifikasi
   WARNING dengan gargalo BROWSERS.

3. Baca hasil dengan ambang dari `scripts/config.py`:

| Metrik | ok | warning | critical |
|---|---|---|---|
| CPU % | ≤60 | ≤85 | >85 |
| RAM % | ≤70 | ≤85 | >85 |
| RAM browser (GB) | ≤3 | ≤6 | >6 |
| Proses browser | ≤30 | ≤60 | >60 |
| Disk bebas % | ≥15 | ≥10 | <10 |
| Latensi API (ms) | ≤200 | ≤500 | >500 |

4. Tindak lanjuti gargalo: tutup tab/ekstensi browser berlebih, hentikan
   proses yatim, bersihkan disk, atau periksa jaringan/endpoint. Jangan
   menyembuhkan gejala dengan mematikan logging.

5. Pemantauan berkelanjutan (opsional):

```bash
python3 "$SKILL_DIR/scripts/monitor.py" --interval 30 --duration 300
python3 "$SKILL_DIR/scripts/monitor.py" --interval 30 --duration 300 --json --output mon.json
```

   Flag: `--alert-cpu` (default 80), `--alert-ram` (default 85), `--json`.

6. Benchmark konektivitas API (opsional):

```bash
python3 "$SKILL_DIR/scripts/api_bench.py" --samples 5
```

7. Untuk biaya/token, jangan mengandalkan `/cost` — gunakan `/usage` (lihat
   bagian Contoh) dan/atau telemetry OTel:

```bash
export CLAUDE_CODE_ENABLE_TELEMETRY=1
export OTEL_METRICS_EXPORTER=otlp        # otlp | prometheus | console | none
export OTEL_EXPORTER_OTLP_PROTOCOL=grpc
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
export OTEL_METRIC_EXPORT_INTERVAL=10000 # default 60000 ms
```

   Metrik yang tersedia: `claude_code.token.usage`, `claude_code.cost.usage`,
   `claude_code.session.count`, `claude_code.lines_of_code.count`,
   `claude_code.commit.count`, `claude_code.pull_request.count`,
   `claude_code.active_time.total`, serta `...tool_result`/`...api_request`.
   Kardinalitas diatur `OTEL_METRICS_INCLUDE_SESSION_ID`,
   `OTEL_METRICS_INCLUDE_ACCOUNT_UUID`, `OTEL_METRICS_INCLUDE_REPOSITORY`.

## Contoh

Di dalam Claude Code, `/usage` menampilkan token sesi berjalan (bagian
Session) dan breakdown limit paket (24 jam terakhir / 7 hari, dari riwayat
sesi lokal mesin itu). Untuk akun API, `/usage` menampilkan pemakaian token;
angka "Estimated cost" bukan tagihan. `/usage` juga menampilkan atribusi
pemakaian ke skills/subagent/plugin/MCP dan rekomendasi yang menunjukkan
pangsa pemakaian, bukan jumlah penghematan.

Untuk telemetry cepat tanpa collector: `OTEL_METRICS_EXPORTER=console` lalu
`OTEL_METRIC_EXPORT_INTERVAL=1000` untuk melihat `claude_code.session.count`
muncul saat sesi dimulai.

## Edge case

- `psutil` tidak ada → skrip keluar dengan pesan; jangan paksa jalan.
- Ambang lama di SKILL (CPU >80, browser >5 GB/40 proses, disk >85% terpakai)
  berbeda dari kode; kode memakai disk *bebas* (warning <15%, critical <10%).
  Gunakan tabel di atas agar konsisten dengan alat.
- `health_check.py --quick` melewati tes jaringan; latensi tidak tersedia.
- Browser headless/otomasi bisa terhitung sebagai browser dan memicu WARNING
  palsu; periksa `--browsers-detail` sebelum menutup proses.
- Lingkungan container/VM: angka host bisa tidak mewakili beban Claude Code.
- OTel: tanpa `CLAUDE_CODE_ENABLE_TELEMETRY=1` tidak ada data; `OTEL_METRIC_
  EXPORT_INTERVAL` minimum efektif ~10 detik.
- Kardinalitas tinggi (session.id, account_uuid) memperbesar biaya backend;
  matikan untuk agregasi jangka panjang.

## Guardrail

- Jangan membunuh proses tanpa memastikan itu browser/agen yang benar; tampilkan
  detail dulu.
- Jangan mencetak token/secret dari environment ke log atau laporan.
- Jangan mengklaim "biaya" dari angka estimasi `/usage`; itu bukan tagihan.
- Jangan memasang `psutil` global tanpa venv; pin versi.
- Jangan menyimpulkan penyebab dari satu sampel; ulangi pengukuran 2× atau
  pakai `monitor.py` untuk periode lebih panjang.

## Kriteria selesai

- `health_check.py` berjalan (exit 0) dan gargalo utama terbaca, atau psutil
  terpasang di venv lalu diulang.
- Tindakan korektif disebut untuk gargalo yang teridentifikasi.
- Bila memakai OTel/`/usage`, metrik/token terlihat di backend atau layar dan
  periode waktunya dinyatakan.
- Pengukuran diulang minimal 2× untuk memastikan bukan kebetulan.

## Sumber

- https://code.claude.com/docs/en/monitoring-usage — variabel OTel, daftar metrik, kontrol kardinalitas
- https://code.claude.com/docs/en/costs — `/usage`, biaya per developer, estimasi vs tagihan
- `scripts/health_check.py`, `scripts/monitor.py`, `scripts/api_bench.py`, `scripts/config.py` (dijalankan lokal)
