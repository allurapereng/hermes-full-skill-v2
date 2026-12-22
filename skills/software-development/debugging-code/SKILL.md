---
name: debugging-code
description: 'Use when a bug needs breakpoints, not print statements.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [debugging, dap, breakpoints, python, go, node, rust, cli]
triggers:
  - "program crash atau output salah, butuh lihat state live"
  - "need breakpoint bersyarat, stepping, atau call stack inspection"
  - "proses hang / deadlock, mau pause dan lihat thread"
  - "print statement tidak cukup cepat menemukan root cause"
dependencies:
  - dap CLI (github.com/AlmogBaku/debug-skill) atau adapter DAP
  - debugger backend sesuai bahasa (debugpy, delve, node inspector)
metadata:
  hermes:
    category: software-development
---

# Debugging code

Debugging interaktif lewat `dap` (CLI di atas Debug Adapter Protocol): pasang breakpoint,
step, baca variabel dan call stack proses yang sedang jalan tanpa restart.

## When to Use

- Program crash, output salah, atau state aneh yang tidak cukup dijelaskan dengan menambah `print`.
- Butuh breakpoint bersyarat, stepping, atau inspeksi variabel pada titik tertentu.
- Proses hang/deadlock: mau `pause` lalu lihat semua thread.
- Perlu attach ke proses yang sudah jalan (server macet, bug hanya muncul di live).

- Bukan untuk: review statis tanpa menjalankan kode (pakai `code-audit`/`security-audit`), profiling performa (pakai profiler), atau debugging jarak jauh yang butuh port debugger terbuka ke publik.

## Alur

1. Cek `command -v dap`. Kalau belum ada, pilih satu metode instalasi dan pin versi.
2. Tentukan hipotesis dan titik breakpoint **tempat bug dimulai**, bukan tempat bug terlihat.
3. Jalankan `dap debug <file> --break ...`, lalu `dap continue` sampai berhenti.
4. Baca state: `dap locals`, `dap eval "<expr>"`, `dap stack`, `dap threads`.
5. Kalau titik salah, geser breakpoint (`dap break add`/`dap break remove`) atau bisect dengan dua breakpoint.
6. Reproduksi ulang setelah fix dengan perintah yang sama; `dap stop` untuk membersihkan daemon.
7. Bandingkan hasil sebelum/sesudah; jangan klaim fix sebelum repro yang sama lolos.

## Perintah nyata

```bash
# instalasi (pilih satu)
brew install AlmogBaku/tap/dap
go install github.com/AlmogBaku/debug-skill/cmd/dap@REVIEWED_TAG
DAP_VERSION=REVIEWED_TAG DAP_SHA256=TRUSTED_PLATFORM_SHA256 bash scripts/install-dap.sh

# mulai sesi
dap debug script.py --break script.py:42
dap debug script.py --break "script.py:42:x > 5"        # kutip spec bersyarat
dap debug app.py --break src/api/routes.py:55 --break src/models/user.py:30
dap debug script.py --break-on-exception raised         # Python; 'all' untuk Go/JS
dap debug script.py --stop-on-entry                    # hanya program kecil

# kendali sesi
dap continue
dap step           # next / step-in / step-out sesuai --help
dap pause          # proses hang: interrupt, auto-context location + locals
dap threads
dap thread <id>
dap stack
dap locals
dap eval "lock.locked()"
dap inspect data --depth 2
dap break add "app.py:45:i == 750"
dap restart        # pakai breakpoint baru
dap stop

# attach ke proses yang sudah jalan
dap debug --attach host:port --backend python
```

## Jebakan

- **Breakpoint di library, bukan di pemanggil.** Break di call site; breakpoint di dalam library sering kena ribuan kali dan bising.
- **Breakpoint tanpa syarat di loop.** Pakai kondisi (`i == 500`) atau `--break-on-exception`; kalau tidak, stepping menghabiskan waktu.
- **`--stop-on-entry` di proyek besar.** Startup code membanjiri sesi; hanya untuk skrip kecil.
- **Debugger mengubah timing.** Race condition bisa hilang saat attach/step; catat bahwa bug hilang saat debug dan uji ulang tanpa debugger.
- **Port debugger = eksekusi kode.** Bind ke localhost; jangan buka adapter ke jaringan publik.
- **Breakpoint bersyarat memanggil getter/function.** Ekspresi kondisi bisa punya efek samping; hindari ekspresi yang mengubah state atau mencetak token.
- **State daemon `dap` bertahan antar panggilan.** Sesi lama bisa mengacaukan `dap debug` berikutnya — `dap stop` dulu.
- **Versi adapter belum tentu cocok.** `dap --help` dan `dap <cmd> --help` adalah sumber kebenaran flag; jangan salin flag dari contoh lama.

## Verifikasi

- Bug yang sama direproduksi sebelum fix dan tidak muncul sesudah fix, dengan perintah yang sama.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/advanced-techniques.md
- references/installing-debuggers.md
- scripts/install-dap.sh

## Sumber

- https://github.com/AlmogBaku/debug-skill — repo `dap` (MIT), daftar perintah dan release.
- https://microsoft.github.io/debug-adapter-protocol/ — spesifikasi Debug Adapter Protocol.
- https://github.com/microsoft/debugpy — backend Python yang dipakai untuk DAP.
- https://pypi.org/project/debugpy/ — versi dan catatan rilis debugpy.
